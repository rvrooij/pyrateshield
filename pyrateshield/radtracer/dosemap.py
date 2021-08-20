"""
Generate dosemap, based on pre-simulated (MCNP6) transmission probabilities

Rob van Rooij
"""

import numpy as np
from skimage.draw import polygon
from scipy import interpolate
import multiprocessing
import os
import pickle


class TransmissionMCNP:
    def __init__(self, LUT):
        self.LUT = LUT
        self.interp = {}
        
    def get(self, material, thickness):
        if material not in self.interp:
            x, y = self.LUT[material].T
            self.interp[material] = interpolate.interp1d(x, np.log(y), fill_value="extrapolate")
        
        return np.exp(self.interp[material](thickness))


class TransmissionArcher:
    def __init__(self, archer_params):
        self.archer_params = archer_params
        
    def get(self, material, thickness):
        a, b, g = self.archer_params[material]
        return ( (1 + b/a)*np.exp(a*g*thickness) - b/a )**(-1/g) 
        

def source_transmission(source, model, MCNP_lookup):
    source_type = source.__class__.__name__
    
    if source_type == "SourceNM":
        isotope = source.isotope.name
        self_shielding = source.self_shielding
        transmission = TransmissionMCNP(MCNP_lookup[isotope][self_shielding])
        h_10 = MCNP_lookup[isotope][self_shielding]["h(10) [uSv/h per MBq/m^2]"]
        source_dose = source.time_integrated_activity_coefficient_mbqh * h_10
                 
    elif source_type == "SourceCT":
        params = [x for x in model.constants.ct if x.kvp == source.kvp][0]
        transmission = TransmissionArcher(params.archer)
        source_dose = source.number_of_exams * source.dlp * params.dcc
        
    elif source_type == "SourceXray":
        params = [x for x in model.constants.xray if x.kvp == source.kvp][0]
        transmission = TransmissionArcher(params.archer)
        source_dose = source.number_of_exams * source.dap * params.dcc
    else:
        raise ValueError("Source type unknown: {}".format(modality))

    return transmission, source_dose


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


class Radtracer:
    def __init__(self):
        quickmap_folder = os.path.dirname(os.path.abspath(__file__))
        self.MCNP_lookup = pickle.load(open(os.path.join(quickmap_folder, "MCNP.pickle"), "rb"))

    def update_project(self, project):
        self.project = project
        self.gridshape = project.dose_map.shape
        self.mesh_cm = project.dose_map.grid
        self.shielding_dict = {s.name: s for s in self.project.shieldings}
    
    def calculate(self, source):
        transmission, source_dose = source_transmission(source, self.project, self.MCNP_lookup)        
        source_ji = self.project.dose_map.to_grid_coords(source.position)

        transmission_map = np.ones(self.gridshape)            
        for wall in self.project.walls:
            vertices_ji = [self.project.dose_map.to_grid_coords(vert) for vert in wall.vertices]
            
            poly = get_polygon(self.gridshape, source_ji, vertices_ji)

            diag_factors = get_diagonal_intersection_factor(poly, source_ji, vertices_ji)
            
            shielding = self.shielding_dict[wall.shielding]
            for material, thickness in shielding.materials:
                transmission_map[poly] *= transmission.get(material, thickness*diag_factors)

        r_squared = (self.mesh_cm.X - source.position[0])**2 + (self.mesh_cm.Y - source.position[1])**2

        return source_dose * transmission_map * 1E-3 * 100**2 / r_squared


class Dosemapper:
    def __init__(self, model, sources):
        self.model = model
        self.sources = sources
        
        quickmap_folder = os.path.dirname(os.path.abspath(__file__))
        self.MCNP_lookup = pickle.load(open(os.path.join(quickmap_folder, "MCNP.pickle"), "rb"))
        
        self.gridshape = model.dose_map.shape
        self.mesh_cm = model.dose_map.grid
        self.shielding_dict = {s.name: s for s in self.model.shieldings}
    
    def __call__(self, task=None):
        if task is None:
            task = range(len(self.sources))
        
        dosemap = np.zeros(self.gridshape)
        for source in [self.sources[i] for i in task]:
            transmission, source_dose = source_transmission(source, self.model, self.MCNP_lookup)
        
            source_ji = self.model.dose_map.to_grid_coords(source.position)

            transmission_map = np.ones(self.gridshape)            
            for wall in self.model.walls:
                vertices_ji = [self.model.dose_map.to_grid_coords(vert) for vert in wall.vertices]
                
                poly = get_polygon(self.gridshape, source_ji, vertices_ji)

                diag_factors = get_diagonal_intersection_factor(poly, source_ji, vertices_ji)
                
                shielding = self.shielding_dict[wall.shielding]
                for material, thickness in shielding.materials:
                    transmission_map[poly] *= transmission.get(material, thickness*diag_factors)

            r_squared = (self.mesh_cm.X - source.position[0])**2 + (self.mesh_cm.Y - source.position[1])**2
            dosemap += source_dose * transmission_map * 100**2 / r_squared
        return dosemap


def get_dosemap(model, sources=None, mp=True):
    if sources is None:
        sources = model.sources_nm + model.sources_ct + model.sources_xray
    
    if os.name != "posix":
        mp = False
        print("Multiprocessing only available for linux")
    
    if not mp or len(sources) < 2:
        return Dosemapper(model, sources)()
    
    dosemap = np.zeros(model.dose_map.shape)
    
    n_proc = min(len(sources), multiprocessing.cpu_count())
    with multiprocessing.Pool(processes=n_proc) as pool:
        dosemapper = Dosemapper(model, sources)
        
        all_tasks = list(range(len(sources)))
        tasks = [all_tasks[i::pool._processes] for i in range(pool._processes)]
        for dm in pool.imap_unordered(dosemapper, tasks):
            dosemap += dm
    
    return dosemap

