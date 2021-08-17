import yaml
import pyshield
from pyrateshield.model import Model
from pyrateshield.quickmap import dosemap, plotting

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
    
    # print("Running pyShield")
    # dm = pyshield.Sources.from_pyrateshield(model).dose_map * 1E3
    # ps = PlotStyle; ps.title = "pyShield"
    # plotting.plot_results(model, dm, ps)    
    
    print("Running quickmap")
    dm = dosemap.get_dosemap(model, sources=model.sources_xray)
    ps = PlotStyle; ps.title = "quickmap"
    plotting.plot_results(model, dm, ps)

