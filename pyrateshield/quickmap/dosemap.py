"""
Generate dosemap, based on pre-simulated (MCNP6) transmission probabilities

Rob van Rooij
"""

import numpy as np
from skimage.draw import polygon

import os
import yaml



def get_archer(source, archer_params):
    source_type = source.__class__.__name__
    
    if source_type == "Nuclear":
        archer = archer_params["NM"][source.Isotope.Name]
        source_dose = source.get_dose() 
                 
    elif source_type == "CT":
        archer = archer_params["CT"][source.kVp]
        source_dose = source.DLP * 1e3 * archer["DCC [uSv/m^2 per mGycm]"]
        
    elif source_type == "Xray":
        archer = archer_params["Bucky"][source.kVp]
        source_dose = source.DAP * archer["DCC [uSv/m^2 per Gycm2]"]
    else:
        raise ValueError("Source type unknown: {}".format(modality))
    return archer, source.Quantity * source_dose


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

    poly = np.array((p1, p3, p4, p2))
    
    return polygon(poly[:,1], poly[:,0], imshape)


def get_diagonal_intersection_factor(poly, source_ij, vertices_ij):
    """ 
    Get diagonal distance factor through wall for every point within polygon (head-on=1, 45deg=sqrt(2))
    """
    r = (poly[0]-source_ij[1], poly[1]-source_ij[0]) # Vector from source to point in polygon
    w = (vertices_ij[1][0]-vertices_ij[0][0], -vertices_ij[1][1]+vertices_ij[0][1]) # Vector orthogonal to wall
    r_in_w = r[0]*w[0] + r[1]*w[1] # Inner product
    mag_r_w = np.linalg.norm(r, axis=0) * (w[0]**2 + w[1]**2)**0.5 # Multiplied magnitude of vectors
    return np.abs(mag_r_w / r_in_w) # 1 / Cos(th)     ( cos(th) = u.v / (|u| |v|) )


def grid_coords(coords_cm, extent, gridshape):
    x, y = coords_cm
    x0, x1, y0, y1 = extent        
    i = (x-x0)/(x1-x0) * gridshape[1] - 0.5
    j = (y1-y)/(y1-y0) * gridshape[0] - 0.5
    return np.array((i, j))


def get_dosemap(layout, extent, gridshape):
    ### FIXME: THis should be changed in the archer.yml file
    package_folder = os.path.dirname(os.path.abspath(__file__))
    archer_params = yaml.safe_load(open(os.path.join(package_folder, 'archer.yaml')))
    for mod in ["CT","Bucky"]:
        for mats in archer_params[mod].values():
            for params in mats.values():
                if isinstance(params, list):
                    params[0] *= 10 # Multiply a and b params for CT and Bucky to convert mm to cm
                    params[1] *= 10
    ###
    
    x0, x1, y0, y1 = extent
    xcoords = x0 + (np.arange(gridshape[1])+0.5)*(x1-x0)/gridshape[1]
    ycoords = y1 - (np.arange(gridshape[0])+0.5)*(y1-y0)/gridshape[0]
    XX, YY = np.meshgrid(xcoords, ycoords, sparse=False)

    dosemap = np.zeros(gridshape)    
    for source in layout.Sources:
        archer, source_dose = get_archer(source, archer_params)
    
        source_ij = grid_coords(source.Position, extent, gridshape)

        transmission_map = np.ones(gridshape)            
        for wall in layout.Walls:
            vertices_ij = [grid_coords(vert, extent, gridshape) for vert in wall.Vertices]
            
            poly = get_polygon(gridshape, source_ij, vertices_ij)
            
            diag_factors = get_diagonal_intersection_factor(poly, source_ij, vertices_ij)
                        
            for material, thickness in wall.Shielding.Materials:                
                a, b, g = archer[material.Name]
                transmission = ( (1 + b/a)*np.exp(a*g*thickness*diag_factors) - b/a )**(-1/g)                    
                transmission_map[poly] *= transmission                

        r_squared = (XX - source.Position[0])**2 + (YY - source.Position[1])**2
        dosemap += source_dose * transmission_map * 100**2 / r_squared
    return dosemap

