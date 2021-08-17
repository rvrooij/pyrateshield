import yaml
from pyrateshield.model import Model
from pyrateshield.quickmap import dosemap, plotting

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


if __name__ == "__main__":
    print(1)
    with open('test_quickmap.yml') as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    model.consistency_check()
    print(2)
    dm = dosemap.get_dosemap(model)
    print(3)
    plotting.plot_results(model, dm, PlotStyle())

    
