import yaml
import pyshield
from pyrateshield.model import Model
from pyrateshield import plotting
import matplotlib.pyplot as plt

IN_FILE = "test_model_in.yml"
OUT_FILE = "test_model_out.yml"


class PlotStyle:
    ColorMapName = "jet"
    ColorMapMin = 0.1
    ColorMapMax = 10
    ColorMapAlpha = 0.5
    ColorMapAlphaGradient = True
    ColorMapAlphaLogScale = True
    ContourLines = [
        [0.1, "black", "dotted", 1.5],
        [0.3, "black", "dashed", 1.5],
        [1.0, "darkred", "solid", 1.5],
        [3.0, "black", "dashdot", 1.5],
    ]
    DisplayUnits = "mSv"
    ColorbarTicks = [0.01, 0.1, 0.2, 0.5, 1, 2, 10, 100]
    Legend = True


def plot_results(model, dosemap, style, ax):
    vscale = {
        "nSV": 1e6,
        "uSv": 1e3,
        "mSv": 1,
        "Sv": 1e-3,
    }[style.DisplayUnits]
    data = dosemap * vscale
    
    ax.imshow(model.floor_plan.image, extent=model.floor_plan.extent)

    plotting.plot_dosemap(ax, model, style, data)    
    plotting.plot_contours(ax, model, style, data)
    plotting.plot_walls(ax, model, style)
    plotting.plot_sources(ax, model, style)    
    plotting.plot_critical_points(ax, model, style)


if __name__ == "__main__":
    with open(IN_FILE) as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    model.consistency_check()
    
    with open(OUT_FILE, "w") as f:
        yaml.dump(model.to_dict(), f, default_flow_style=False)


    dm_pyshield = model.get_pyshield_dose_map()
    dm_quickmap = model.get_quickmap_dose_map()
    
        
    fig, ax = plt.subplots()
    ax.set_title("pyShield")
    plot_results(model, dm_pyshield, PlotStyle, ax)    
    
    fig, ax = plt.subplots()
    ax.set_title("Quickmap")
    plot_results(model, dm_quickmap, PlotStyle, ax)

    plt.show()
