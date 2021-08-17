from pyrateshield import model
import yaml
from pyrateshield.quickmap import plotting
import matplotlib.pyplot as plt
import os

with open('project2.yml') as file:
    data = yaml.safe_load(file)
    
project = model.Model.from_dict(data)
project.floor_plan.filename = os.path.join(os.getcwd(), 'floor_plan.bmp')

project.consistency_check()


#%timeit pyshield_map_dose_map = project.get_pyshield_dose_map()
# 32.4 s ± 2.75 s per loop (mean ± std. dev. of 7 runs, 1 loop each)

# %timeit quick_map_dose_map = project.get_quickmap_dose_map()
#5.4 s ± 242 ms per loop (mean ± std. dev. of 7 runs, 1 loop each)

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
    
    project.match_extent_to_floor_plan()
    
    pyshield_map_dose_map = project.get_pyshield_dose_map()

    quick_map_dose_map = project.get_quickmap_dose_map()
    
  

    fig, axx = plt.subplots(1,2)
    
    print("Running pyShield")
    #dm = model.get_pyshield_dose_map()
    ps = PlotStyle; ps.title = "pyShield"
    plotting.plot_results(project, pyshield_map_dose_map, ps, axx[0])    
    
    print("Running quickmap")
    #dm = project.get_quickmap_dose_map()
    ps = PlotStyle; ps.title = "quickmap"
    plotting.plot_results(project, quick_map_dose_map , ps, axx[1])
    plt.show()

