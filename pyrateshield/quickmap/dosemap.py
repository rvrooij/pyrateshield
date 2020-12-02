import matplotlib.pyplot as plt
import numpy as np
from skimage.draw import polygon
from PIL import Image
import os
import yaml

from . import plotting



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
            
def load_config(folder):
    yml_files = ("config.yml", "barriers.yml", "shieldings.yml", "formatting.yml", "sources.yml")
    return [yaml.safe_load(open(os.path.join(folder,fp))) for fp in yml_files]

def get_material_name_and_rho_scaling(material):
    # Material can have a custom density. I.e.,  material = 'Concrete 3.5'
    name_density = material.split()
    rho_scaling = 1.
    material_name = name_density[0]
    if len(material_name) == 2:
        material_density = float(name_density[1])
        default_density = {
            "Lead": 11.34,
            "Concrete": 2.35,
            "Robalith": 3.5,
        }[material_name]
        rho_scaling = material_density/default_density
    return material_name, rho_scaling

def get_archer(source, modality, archer_params):
    if modality == "NM":
        # Source is a radioisotope
        archer = archer_params["NM"][source["Isotope"]]
        act = source["Activity [MBq]"]
        dur = source["Duration [h]"]        
        MBq_hours = act * dur
        source_dose = MBq_hours * archer["h(10) [uSv/m^2 per MBqhours]"]   
                 
    elif modality == "CT":
        # Source is patient scatter from CT
        archer = archer_params["CT"][source["kVp"]]
        source_dose = source["DLP [Gycm]"] * 1e3 * archer["DCC [uSv/m^2 per mGycm]"]
        
    elif modality == "Xray":
        # Source is patient scatter from Bucky
        archer = archer_params["Bucky"][source["kVp"]]
        source_dose = source["DAP [Gycm2]"] * archer["DCC [uSv/m^2 per Gycm2]"]
    else:
        raise ValueError("Source type unknown: {}".format(modality))
    return archer, source["Number of exams"] * source_dose

def get_archer_new(source, modality, archer_params):
    if modality == "NM":
        # Source is a radioisotope
        archer = archer_params["NM"][source.Isotope]
        act = source.Activity
        dur = source.Duration       
        MBq_hours = act * dur
        source_dose = MBq_hours * archer["h(10) [uSv/m^2 per MBqhours]"]   
                 
    elif modality == "CT":
        # Source is patient scatter from CT
        archer = archer_params["CT"][source.kVp]
        source_dose = source.DLP * 1e3 * archer["DCC [uSv/m^2 per mGycm]"]
        
    elif modality == "Xray":
        # Source is patient scatter from Bucky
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


def get_dosemap_new(layout, dosemap_shape, extent_dosemap):

    package_folder = os.path.dirname(os.path.abspath(__file__))
    archer_params = yaml.safe_load(open(os.path.join(package_folder, 'archer.yaml')))
    for mod in ["CT","Bucky"]:
        for mats in archer_params[mod].values():
            for params in mats.values():
                if isinstance(params, list):
                    params[0] *= 10 # Multiply a and b params for CT and Bucky to convert mm to cm
                    params[1] *= 10


    dosemap = np.zeros(dosemap_shape)
    pixsize_cm = layout.SampleSpacing
    origin_cm = layout.origin

    xcoords = (np.arange(dosemap.shape[1])+0.5)*pixsize_cm - origin_cm[0]
    ycoords = (np.arange(dosemap.shape[0])+0.5)*pixsize_cm - origin_cm[1]
    XX, YY = np.meshgrid(xcoords, ycoords, sparse=False)
    
    for source in layout.Sources:
        modality = source.get_type()
        archer, source_dose = get_archer_new(source, modality, archer_params)
    
        source_cm = np.array((source.Location[0], source.Location[1]))
        source_pix = (source_cm + origin_cm) / pixsize_cm - 0.5

        transmission_map = np.ones(dosemap_shape)            
        for wall in layout.Walls:
            vertices_cm = np.array(wall.Vertices)
            vertices_pix = (vertices_cm + origin_cm) / pixsize_cm - 0.5
            poly = get_polygon(dosemap_shape, source_pix, vertices_pix)
            
            #FIXME: layout and model class needs fixing
            compmaterial = [m for m in layout.Materials if m.Name==wall.Material][0]
            for mat in compmaterial.MaterialList:
                thickness_cm = float(mat.Thickness)
                material_name, rho_scaling = get_material_name_and_rho_scaling(mat.Name)
                a, b, g = archer[material_name]
                transmission = ( (1 + b/a)*np.exp(a*g*rho_scaling*thickness_cm) - b/a )**(-1/g)                    
                transmission_map[poly] *= transmission
                
        #plt.imshow(transmission_map, origin="lower"); plt.show()

        r_squared = ((XX - source_cm[0])**2 + (YY - source_cm[1])**2)
        dosemap += source_dose * transmission_map * 100**2 / r_squared
    return dosemap


def get_dosemap(sources, barriers, shieldings, dosemap_shape, origin_cm, pixsize_cm, archer_params):
    dosemap = np.zeros(dosemap_shape)

    xcoords = (np.arange(dosemap.shape[1])+0.5)*pixsize_cm - origin_cm[0]
    ycoords = (np.arange(dosemap.shape[0])+0.5)*pixsize_cm - origin_cm[1]
    XX, YY = np.meshgrid(xcoords, ycoords, sparse=False)
    
    for modality, sourcelist in sources.items():
        for source in sourcelist:
            archer, source_dose = get_archer(source, modality, archer_params)
        
            source_cm = np.array((source["x [cm]"], source["y [cm]"]))
            source_pix = (source_cm + origin_cm) / pixsize_cm - 0.5

            transmission_map = np.ones(dosemap_shape)            
            for barrier in barriers:
                vertices_cm = np.array(barrier["Vertices"])
                vertices_pix = (vertices_cm + origin_cm) / pixsize_cm - 0.5
                poly = get_polygon(dosemap_shape, source_pix, vertices_pix)
                
                for mat in shieldings[barrier["Shielding"]]:
                    thickness_cm = float(mat["Thickness [cm]"])
                    material_name, rho_scaling = get_material_name_and_rho_scaling(mat["Material"])                
                    a, b, g = archer[material_name]
                    transmission = ( (1 + b/a)*np.exp(a*g*rho_scaling*thickness_cm) - b/a )**(-1/g)                    
                    transmission_map[poly] *= transmission
            #plt.imshow(transmission_map, origin="lower"); plt.show()

            r_squared = ((XX - source_cm[0])**2 + (YY - source_cm[1])**2)
            dosemap += source_dose * transmission_map * 100**2 / r_squared
    return dosemap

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
    
