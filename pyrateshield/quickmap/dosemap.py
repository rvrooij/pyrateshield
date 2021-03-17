import numpy as np
from scipy.interpolate import interp1d
from skimage.draw import polygon
from .grid import Grid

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


def get_dosemap(layout, extent):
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
    
    pixsize_cm = layout.SampleSpacing
    origin_cm = layout.origin_cm
    
    grid = Grid.cartesian_grid_by_extent(extent=extent, grid_spacing=pixsize_cm)
    dosemap = np.zeros(grid.shape)
    
    px = interp1d(grid.X[0], np.arange(grid.shape[1]), kind='linear')
    py = interp1d(grid.Y[:,0], np.arange(grid.shape[0]), kind='linear')
        
    for source in layout.Sources:
        archer, source_dose = get_archer(source, archer_params)
    
        source_grid = np.array([px(source.Position[0]), py(source.Position[1])])

        transmission_map = np.ones(grid.shape)            
        for wall in layout.Walls:
            vertices_grid = np.array([(px(v[0]), py(v[1])) for v in wall.Vertices])
            
            poly = get_polygon(grid.shape, source_grid, vertices_grid)
                        
            for material, thickness in wall.Shielding.Materials:                
                a, b, g = archer[material.Name]
                transmission = ( (1 + b/a)*np.exp(a*g*thickness) - b/a )**(-1/g)                    
                transmission_map[poly] *= transmission                

        r_squared = ((grid.X - source.Position[0])**2 + (grid.Y - source.Position[1])**2)
        dosemap += source_dose * transmission_map * 100**2 / r_squared
    return dosemap




''' OLD

import matplotlib.pyplot as plt
from PIL import Image
from . import plotting

   
def load_config(folder):
    yml_files = ("config.yml", "barriers.yml", "shieldings.yml", "formatting.yml", "sources.yml")
    return [yaml.safe_load(open(os.path.join(folder,fp))) for fp in yml_files]



def load_image(filepath): 
    """Load the png image and retrieve the pixel size from the DPI metadata"""    
    img = Image.open(filepath)
    dpi = img.info['dpi'][0]
    return plt.imread(filepath), dpi

def get_extent(shape, scale, origin):
    """ Return boundaries of the image in physical coordinates """
    extent_pix = (0, shape[1], 0, shape[0])
    extent_cm = (extent_pix[0]*scale - origin[0],
                 extent_pix[1]*scale - origin[0],
                 extent_pix[2]*scale - origin[1],
                 extent_pix[3]*scale - origin[1])
    return extent_cm



def plot_result(config, sources, barriers, shieldings, formatting, floor_plan, pixelsize_cm, origin_cm, dosemap, dosemap_spacing_cm, savefile):
    extent_floorplan = get_extent(floor_plan.shape, scale=pixelsize_cm, origin=origin_cm)
    extent_dosemap = get_extent(dosemap.shape, scale=dosemap_spacing_cm, origin=origin_cm)    
    
    plt.rcParams['font.size'] = 9
    plt.rcParams['legend.borderaxespad'] = 0
    
    vscale = {
        "nSV": 1e3,
        "uSv": 1,
        "mSv": 1e-3,
        "Sv": 1e-6,
    }
    scaled_dosemap = dosemap * vscale[config["Display units"]]
    
    fig, ax = plt.subplots(figsize=(14,7), dpi=100)
    ax.format_coord = plotting.Formatter(scaled_dosemap, origin_cm, dosemap_spacing_cm, config["Display units"])  
    ax.imshow(floor_plan, extent=extent_floorplan)
    
    im = plotting.plot_dosemap(ax, scaled_dosemap, extent_dosemap, config)
    cbar = fig.colorbar(im, ax=ax, ticks=config["Colorbar ticks"], format='$%s$', spacing='proportional', drawedges=False)   
    cbar.solids.set_edgecolor("face")
    
    plotting.plot_sources(ax, sources)
    plotting.plot_contours(ax, scaled_dosemap, extent_dosemap, config["Contour lines"], config["Display units"])
    plotting.plot_shielding(ax, barriers, shieldings, formatting)
    
    plt.savefig(savefile, dpi=150, bbox_inches='tight', pad_inches=0.02)
    plt.tight_layout()
    plt.show()


def prepare_layout(folder):
    ### Load data
    floor_plan_path = os.path.join(folder, "floor_plan.png")
    config, barriers, shieldings, formatting, sources = load_config(folder)
    savefile = os.path.join(folder, "dosemap.png")

    dosemap_spacing_cm = config["Sample spacing [cm]"] # cm per pixel of the calculated dosemap
    scale_of_drawing = config["Scale of drawing"]
    pixelsize_cm = config["Pixelsize [cm]"] # scale in cm/pixel to convert pixels to cm
    origin_cm = np.array( config["Origin"] ) # 2 element vector in cm defining the origin

    #FIXME Remove archer params for isotopes and replace by MCNP simulated lookup tables
    package_folder = os.path.dirname(os.path.abspath(__file__))
    archer_params = yaml.safe_load(open(os.path.join(package_folder, 'archer.yaml')))
    for mod in ["CT","Bucky"]:
        for mats in archer_params[mod].values():
            for params in mats.values():
                if isinstance(params, list):
                    params[0] *= 10 # Multiply a and b params for CT and Bucky to convert mm to cm
                    params[1] *= 10
    ###
    
    floor_plan, dpi = load_image(floor_plan_path)
    if not pixelsize_cm:
        pixelsize_cm = scale_of_drawing * 2.54 / dpi #  2.54 cm per inch
    
    floorplan_dimensions = np.array(floor_plan.shape[:2]) * pixelsize_cm
    dosemap_shape = np.ceil(floorplan_dimensions / dosemap_spacing_cm).astype(int)
    
    return floor_plan, config, barriers, shieldings, formatting, sources, dosemap_shape, origin_cm, pixelsize_cm, dosemap_spacing_cm, archer_params



def run(folder):
    savefile = os.path.join(folder, "dosemap.png")
    floor_plan, config, barriers, shieldings, formatting, sources, dosemap_shape, origin_cm, pixelsize_cm, dosemap_spacing_cm, archer_params = prepare_layout(folder)

    dosemap = get_dosemap(sources, barriers, shieldings, dosemap_shape, origin_cm, dosemap_spacing_cm, archer_params)
    
    plot_result(config, sources, barriers, shieldings, formatting, floor_plan, pixelsize_cm, origin_cm, dosemap, dosemap_spacing_cm, savefile)
'''
