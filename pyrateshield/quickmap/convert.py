import numpy as np
from PIL import Image
import os
import shutil
import yaml
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba

from .parse_svg import get_contents

def load_image(filepath): 
    """Load the png image and retrieve the pixel size from the DPI metadata"""    
    img = Image.open(filepath)
    dpi = img.info['dpi'][0]
    return plt.imread(filepath), dpi


def convert_sources(source_list, pixelsize_cm, offset_pix):
    nm_sources = []
    ct_sources = []
    xr_sources = []
    sources = {"NM": nm_sources, "CT": ct_sources, "Xray": xr_sources}
    
    
    for source in source_list:
        if "Isotope" in source: # Source is a radioisotope   
            nm_sources.append({
                "Activity [MBq]": source["MBq hours"],
                "Decay correction": True,
                "Isotope": source["Isotope"] + ("-Body" if source["Self shielding"]=="Body" else ""),
                "Name": source["Name"],
                "Number of exams": 1,
                "Duration [h]": 1,
                "x [cm]": round(source["x (px)"]*pixelsize_cm),
                "y [cm]": round((offset_pix-source["y (px)"])*pixelsize_cm),
            })
            
        elif "DLP mGycm" in source: # Source is patient scatter from CT
            ct_sources.append({
                "DLP [Gycm]": source["DLP mGycm"] + "/1000",
                "kVp": source["kVp"],
                "Name": source["Name"],
                "Body part": "Body",
                "Number of exams": 1,
                "x [cm]": round(source["x (px)"]*pixelsize_cm),
                "y [cm]": round((offset_pix-source["y (px)"])*pixelsize_cm),
            })
            
        elif "DAP Gycm2" in source: # Source is patient scatter from Bucky
            xr_sources.append({
                "DAP [Gycm2]": source["DAP Gycm2"],
                "kVp": source["kVp"],
                "Name": source["Name"],
                "Number of exams": 1,
                "x [cm]": round(source["x (px)"]*pixelsize_cm),
                "y [cm]": round((offset_pix-source["y (px)"])*pixelsize_cm),
            })
        else:
            raise ValueError("Source type unknown...")
    
    return sources


def convert_conf(conf):
    new_conf = {
        "Origin": [0, 0], # The origin of the image in cm (relative to the bottom left corner of the image)
        "Pixelsize [cm]": 0, # Size of each pixel in cm. 
        "Scale of drawing": 1/float(conf["Scale of drawing"]), # Scale, i.e. 100:1.  This is ignored unless Pixelsize is given 
        "Sample spacing [cm]": 5, # Sample dose on a regular grid with this spacing
    }
        
    cpy = ["Display units", "Contour lines", "Colorbar ticks", "Colormap name", "Colormap min", "Colormap max", 
           "Colormap log scale", "Colormap alpha", "Colormap alpha gradient"]
    
    for key in cpy:
        new_conf[key] = conf[key]

    return new_conf



def convert(path, svg_path):
    with open(path) as f:
        conf = yaml.safe_load(f)
        
    folder = os.path.join(os.path.dirname(path))
    
    floor_plan_path = os.path.join(folder, conf["Shielding filepath"])
    floor_plan, dpi = load_image(floor_plan_path)
    pixelsize_cm = 1/float(conf["Scale of drawing"]) * 2.54 / dpi #  2.54 cm per inch
    offset_pix = floor_plan.shape[0]
    
    if not os.path.exists(os.path.join(folder, "floor_plan.png")):
        shutil.copy(floor_plan_path, os.path.join(folder, "floor_plan.png"))
    
    config = convert_conf(conf)
    sources = convert_sources(conf["Sources"], pixelsize_cm, offset_pix)
    
    
    formatting = {"Shieldings": {}}
    shieldings = {}
    for ii, (color, (material, thickness)) in enumerate( conf["Shielding color codes"].items() ):
        ref = "S{}".format(ii)
        shieldings[ref] = [{"Material": material, "Thickness [cm]": thickness}]
        formatting["Shieldings"][ref] = {"color": color, "linewidth": 1 }
    
    
    text_items, wall_items, image_items, bounds = get_contents(svg_path)            
    
    to_cm = lambda doc_units: round(doc_units * 25.4/72 / 10 / float(conf["Scale of drawing"])) # 72pt=25.4mm, 10mm=1cm
    
    barriers = []
    for PX, PY, closed, sc, fc, strokewidth in wall_items:
        PX = [to_cm(x) for x in PX]
        PY = [to_cm(x) for x in PY]

        if fc and not sc:
            # Probably a rectangle
            sc = fc

        if sc:    
            if closed:
                PX.append(PX[0]); PY.append(PY[0])

            found = False
            for ref, fmt in formatting["Shieldings"].items():
                color_distance = np.linalg.norm(np.array(sc) - np.array(to_rgba(fmt["color"].lower())))
                if color_distance < 0.05: 
                    found = True
                    fmt["linewidth"] = round(72/25.4 * strokewidth, 1) # 72pt = 25.4mm 
                    break

            if not found:
                continue

            for i in range(len(PX)-1):
                wall = {
                    "Shielding": ref,
                    "Name": "",
                    "Units": "cm",
                    "Vertices": [[PX[i], PY[i]], [PX[i+1], PY[i+1]]]
                    }
                barriers.append(wall)
    
    
    with open(os.path.join(folder, "config.yml"), "w") as f:
        yaml.dump(config, f, default_flow_style=False)
    with open(os.path.join(folder, "sources.yml"), "w") as f:
        yaml.dump(sources, f, default_flow_style=False)
    with open(os.path.join(folder, "barriers.yml"), "w") as f:
        yaml.dump(barriers, f, default_flow_style=False)
    with open(os.path.join(folder, "shieldings.yml"), "w") as f:
        yaml.dump(shieldings, f, default_flow_style=False)
    with open(os.path.join(folder, "formatting.yml"), "w") as f:
        yaml.dump(formatting, f, default_flow_style=False)
    
