import yaml
import pyshield
from pyrateshield.model import Model
from pyrateshield.quickmap import plotting
import matplotlib.pyplot as plt

IN_FILE = "test_model_in.yml"
OUT_FILE = "test_model_out.yml"


class PlotStyle:
    title = "Dosemap"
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


if __name__ == "__main__":
    with open(IN_FILE) as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    model.consistency_check()
    
    with open(OUT_FILE, "w") as f:
        yaml.dump(model.to_dict(), f, default_flow_style=False)

    fig, axx = plt.subplots(1,2)
    
    print("Running pyShield")
    dm = model.get_pyshield_dose_map()
    ps = PlotStyle; ps.title = "pyShield"
    plotting.plot_results(model, dm, ps, axx[0])    
    
    print("Running quickmap")
    dm = model.get_quickmap_dose_map()
    ps = PlotStyle; ps.title = "quickmap"
    plotting.plot_results(model, dm, ps, axx[1])
        
    plt.show()
