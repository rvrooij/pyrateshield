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
        

def source_transmission(source, project, MCNP_lookup):
    source_type = source.__class__.__name__
    
    if source_type == "SourceNM":
        isotope = source.isotope.name
        self_shielding = source.self_shielding
        transmission = TransmissionMCNP(MCNP_lookup[isotope][self_shielding])
        h_10 = MCNP_lookup[isotope][self_shielding]["h(10) [uSv/h per MBq/m^2]"]
        source_dose = source.time_integrated_activity_coefficient_mbqh * h_10
                 
    elif source_type == "SourceCT":
        params = [x for x in project.constants.ct if x.kvp == source.kvp][0]
        transmission = TransmissionArcher(params.archer)
        source_dose = source.number_of_exams * source.dlp * params.dcc
        
    elif source_type == "SourceXray":
        params = [x for x in project.constants.xray if x.kvp == source.kvp][0]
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

def ccw(A,B,C):
    # Is counter-clockwise?
    return (C[1]-A[1]) * (B[0]-A[0]) > (B[1]-A[1]) * (C[0]-A[0])

def intersect(A,B,C,D):
    # Return true if line segments AB and CD intersect
    return ccw(A,C,D) != ccw(B,C,D) and ccw(A,B,C) != ccw(A,B,D)
import matplotlib.pyplot as plt
def pointdose_single_source(source, project):
    folder = os.path.dirname(os.path.abspath(__file__))
    MCNP_lookup = pickle.load(open(os.path.join(folder, "MCNP.pickle"), "rb"))
        
    shielding_dict = {s.name: s for s in project.shieldings}
    transmission, source_dose = source_transmission(source, project, MCNP_lookup)
    
    for crit_point in project.critical_points:
        point = crit_point.position
        for wall in project.walls:            
            if intersect(point, source.position, wall.vertices[0], wall.vertices[1]):
                print("Intersect!", point, source.position, wall.vertices[0], wall.vertices[1])
                print(get_diagonal_intersection_factor(point, source.position, wall.vertices))
            else:
                print("Nope", point, source.position, wall.vertices[0], wall.vertices[1])
            
            
            fig, ax = plt.subplots()
            ax.plot([source.position[0], point[0]], [source.position[1], point[1]])
            ax.plot([wall.vertices[0][0], wall.vertices[1][0]], [wall.vertices[0][1], wall.vertices[1][1]])
            ax.set_aspect(1)
            plt.show()

    


def dosemap_single_source(source, project, MCNP_lookup, mesh_cm):
    shielding_dict = {s.name: s for s in project.shieldings}
    transmission, source_dose = source_transmission(source, project, MCNP_lookup)
    source_ji = project.dose_map.to_grid_coords(source.position)
    transmission_map = np.ones(project.dose_map.shape)            
    for wall in project.walls:
        vertices_ji = [project.dose_map.to_grid_coords(vert) for vert in wall.vertices]
        
        poly = get_polygon(transmission_map.shape, source_ji, vertices_ji)

        diag_factors = get_diagonal_intersection_factor(poly, source_ji, vertices_ji)
        
        shielding = shielding_dict[wall.shielding]
        for material, thickness in shielding.materials:
            transmission_map[poly] *= transmission.get(material, thickness*diag_factors)

    r_squared = (mesh_cm.X - source.position[0])**2 + (mesh_cm.Y - source.position[1])**2
    return source_dose * transmission_map * 1E-3 * 100**2 / r_squared



class Radtracer:
    def __init__(self):
        folder = os.path.dirname(os.path.abspath(__file__))
        self.MCNP_lookup = pickle.load(open(os.path.join(folder, "MCNP.pickle"), "rb"))

    def update_project(self, project):
        self.project = project
        self.mesh_cm = project.dose_map.grid
    
    def calculate(self, source):    
        return dosemap_single_source(source, self.project, self.MCNP_lookup, self.mesh_cm)


class Dosemapper:
    def __init__(self, project, sources):
        folder = os.path.dirname(os.path.abspath(__file__))
        self.MCNP_lookup = pickle.load(open(os.path.join(folder, "MCNP.pickle"), "rb"))
        
        self.project = project
        self.sources = sources              
        self.mesh_cm = project.dose_map.grid
    
    def calculate(self, task):
        source_list = [self.sources[i] for i in task]
        return sum( dosemap_single_source(source, self.project, self.MCNP_lookup, self.mesh_cm) for source in source_list )


def get_dosemap(project, sources=None, mp=True):
    if sources is None:
        sources = project.sources_nm + project.sources_ct + project.sources_xray
    
    if os.name != "posix":
        mp = False
        print("Multiprocessing only available for linux")
    
    all_tasks = list(range(len(sources)))    
    if not mp or len(sources) < 2:
        dosemap = Dosemapper(project, sources).calculate(all_tasks)
    else:
        dosemapper = Dosemapper(project, sources)
        n_proc = min(len(sources), multiprocessing.cpu_count())
        with multiprocessing.Pool(n_proc) as pool:
            tasks = [all_tasks[i::pool._processes] for i in range(pool._processes)]
            dosemap = sum( pool.imap_unordered(dosemapper.calculate, tasks) )
    return dosemap

