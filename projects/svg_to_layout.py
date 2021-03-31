import os
import yaml
from svg.extract import walls_and_floorplan
this_folder = os.path.dirname(os.path.realpath(__file__))


shieldings = {
    "black": ("Lead", 0),
    "blue": ("Lead", 0.2),
    "lime": ("Lead", 0.4),
    "darkgreen": ("Lead", 0.5),
    "magenta": ("Lead", 0.7),
    "yellow": ("Concrete", 12),
}


scale = 1/100
bounds = [0,0,700,580] #None, 'auto' or (xmin,ymin,xmax,ymax). None: full image, 'auto': crop around walls
dpi = 200
origin_cm = [660, 960]
project_folder = os.path.join(this_folder, "Project")


svg_path = os.path.join(project_folder, "azu.svg")
floor_plan_path = os.path.join(project_folder, "floor_plan.png")
walls = walls_and_floorplan(svg_path, floor_plan_path, scale, bounds=bounds, dpi=dpi, shieldings=shieldings)

# Shift origin
for wall in walls:
    for v in wall["Vertices"]:
        v[0] -= origin_cm[0]
        v[1] -= origin_cm[1]


### Create the YAML file
yaml_dict = {
    "Sources": {"CT": [], "Nuclear": [], "Xray": []},
    "Critical Points": [],
    "Dosemap": {
        "Colorbar ticks": [0.01, 0.1, 0.2, 0.5, 1, 2, 10, 100],
        "Colormap alpha": 0.5,
        "Colormap alpha gradient": True,
        "Colormap log scale": True,
        "Colormap max": 10.0,
        "Colormap min": 0.01,
        "Colormap name": "jet",
        "Contour lines": [
            [0.1, "black", "dotted", 1.5],
            [0.3, "black", "dashed", 1.5],
            [1.0, "darkred", "solid", 1.5],
            [3.0, "black", "dashdot", 1.5],
        ],
        "Display units": "mSv",
        "GridSize": 200,
    },
    "Floorplan": {
        "Filename": "floor_plan.png",
        "Origin": origin_cm,
        "Pixelsize [cm]": 2.54/(scale * dpi),  # 1inch=2.54cm
        "Scale of drawing": scale
    },
    "Shieldings": [],
    "Walls": walls,
}

for color, (basematerial, thickness) in shieldings.items():
    yaml_dict["Shieldings"].append({
            "Materials": [{"BaseMaterial": basematerial, "Thickness [cm]": thickness}],
            "Name": color,
            "color": color,
            "linewidth": 3.2,
        })

with open(os.path.join(project_folder, "layout_autogen.yml"), "w") as f:
    yaml.dump(yaml_dict, f, default_flow_style=False)

