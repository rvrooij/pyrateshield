"""
Generate dosemap, based on pre-simulated (MCNP6) transmission probabilities

Rob van Rooij
"""

import numpy as np
from skimage.draw import polygon
from scipy import interpolate

import os
import yaml
import pickle


class TransmissionMCNP:
    def __init__(self, LUT):
        self.LUT = LUT
        self.interp = {}
        
    def get(self, material, thickness):
        if material not in self.interp:
            x, y = self.LUT[material].T
            self.interp[material] = interpolate.interp1d(x, np.log(y), fill_value="extrapolate")
        try:
            return np.exp(self.interp[material](thickness))
        except ValueError:
            print(material, thickness)


class TransmissionArcher:
    def __init__(self, archer_params):
        self.archer_params = archer_params
        
    def get(self, material, thickness):
        a, b, g = self.archer_params[material]
        return ( (1 + b/a)*np.exp(a*g*thickness) - b/a )**(-1/g) 


def time_integrated_activity(source, model):    
    if source.apply_decay_correction:
        isotope = [x for x in model.constants.isotopes if x.name == source.isotope][0]
        lambda_hour = np.log(2) / isotope.half_life
        
        if source.apply_biological_decay:
            lambda_hour += np.log(2) / source.biological_halflife_hours
        
        # Integrate A dt from time 0->T  ->  A/lambda [1 - Exp(-lambda T)]  / (3600 sec/hour)
        TAC = source.activity / lambda_hour * (1 - np.exp(-lambda_hour * source.duration))
    else:
        TAC = source.activity * source.duration
    return TAC
        

def source_transmission(source, model, archer_lookup, MCNP_lookup):
    source_type = source.__class__.__name__
    
    if source_type == "SourceNM":
        isotope = source.isotope
        self_shielding = source.self_shielding
        transmission = TransmissionMCNP(MCNP_lookup[isotope][self_shielding])
        h_10 = MCNP_lookup[isotope][self_shielding]["h(10) [uSv/h per MBq/m^2]"]
        source_dose = time_integrated_activity(source, model) * h_10
                 
    elif source_type == "SourceCT":
        archer_params = archer_lookup["CT"][source.kvp]
        transmission = TransmissionArcher(archer_params)
        source_dose = source.dlp * 1e3 * archer_params["DCC [uSv/m^2 per mGycm]"]
        
    elif source_type == "SourceXray":
        archer_params = archer_lookup["Bucky"][source.kvp]
        transmission = TransmissionArcher(archer_params)
        source_dose = source.dap * archer_params["DCC [uSv/m^2 per Gycm2]"]
    else:
        raise ValueError("Source type unknown: {}".format(modality))

    return transmission, source.number_of_exams * source_dose


def unit_vector(vector):
    return vector / np.linalg.norm(vector)


def get_polygon(imshape, source, line):
    p1 = np.array(line[0])
    p2 = np.array(line[1])
    
    uv1 = unit_vector(p1-source)
    uv2 = unit_vector(p2-source)
    angle = np.arccos(np.clip(np.dot(uv1, uv2), -1.0, 1.0))
    
    min_dist = np.sqrt(imshape[0]**2 + imshape[1]**2)+1
    d = min_dist/np.cos(0.5*angle)

    p3 = source + d*uv1
    p4 = source + d*uv2

    poly = np.array((p1, p3, p4, p2)).T
    
    return polygon(poly[0], poly[1], imshape)


def get_diagonal_intersection_factor(poly, source_ji, vertices_ji):
    """ 
    Get diagonal distance factor through wall for every point within polygon (head-on=1, 45deg=sqrt(2))
    """
    r = (poly[0]-source_ji[0], poly[1]-source_ji[1]) # Vectors from source to points in polygon
    w = (vertices_ji[1][1]-vertices_ji[0][1], -vertices_ji[1][0]+vertices_ji[0][0]) # Vector orthogonal to wall (vec=v1-v0, w=(vec_y,-vec_x))
    r_in_w = r[0]*w[0] + r[1]*w[1] # Inner product for every vector in r with w
    mag_r_w = np.linalg.norm(r, axis=0) * (w[0]**2 + w[1]**2)**0.5 # Multiplied magnitude of vectors
    return np.abs(mag_r_w / r_in_w) # 1 / Cos(th)     ( cos(th) = u.v / (|u| |v|) )


def grid_coords(coords_cm, extent, gridshape):
    x, y = coords_cm
    x0, x1, y0, y1 = extent
    j = (y1-y)/(y1-y0) * gridshape[0] - 0.5
    i = (x-x0)/(x1-x0) * gridshape[1] - 0.5
    return np.array((j, i))


def get_dosemap(model):
    package_folder = os.path.dirname(os.path.abspath(__file__))
    archer_lookup = yaml.safe_load(open(os.path.join(package_folder, "archer.yaml")))
    MCNP_lookup = pickle.load(open(os.path.join(package_folder, "MCNP.pickle"), "rb"))
    
    gridshape = model.dose_map.get_shape()
    extent = model.dose_map.extent
    x0, x1, y0, y1 = extent    
    
    xcoords = x0 + (np.arange(gridshape[1])+0.5)*(x1-x0)/gridshape[1]
    ycoords = y1 - (np.arange(gridshape[0])+0.5)*(y1-y0)/gridshape[0]
    XX, YY = np.meshgrid(xcoords, ycoords, sparse=False)

    dosemap = np.zeros(gridshape)    
    for source in model.sources_nm + model.sources_ct + model.sources_xray:
        transmission, source_dose = source_transmission(source, model, archer_lookup, MCNP_lookup)
    
        source_ji = grid_coords(source.position, extent, gridshape)

        transmission_map = np.ones(gridshape)            
        for wall in model.walls_with_shielding:
            vertices_ji = [grid_coords(vert, extent, gridshape) for vert in wall.vertices]
            
            poly = get_polygon(gridshape, source_ji, vertices_ji)

            diag_factors = get_diagonal_intersection_factor(poly, source_ji, vertices_ji)
                        
            for material, thickness in wall.shielding.materials:
                transmission_map[poly] *= transmission.get(material, thickness*diag_factors)

        r_squared = (XX - source.position[0])**2 + (YY - source.position[1])**2
        dosemap += source_dose * transmission_map * 100**2 / r_squared
    return dosemap

