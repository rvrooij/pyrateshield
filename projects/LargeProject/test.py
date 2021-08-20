from pyrateshield import model, dosemapper
import yaml
from pyrateshield import plotting
import matplotlib.pyplot as plt
import os
import time

with open('project.yml') as file:
    data = yaml.safe_load(file)
    
project = model.Model.from_dict(data)
project.floor_plan.filename = os.path.join(os.getcwd(), 'floor_plan.bmp')

project.consistency_check()


#%timeit pyshield_map_dose_map = project.get_pyshield_dose_map()
# 32.4 s ± 2.75 s per loop (mean ± std. dev. of 7 runs, 1 loop each)

# %timeit radtracer_dose_map = project.get_radtracer_dose_map()
#5.4 s ± 242 ms per loop (mean ± std. dev. of 7 runs, 1 loop each)

def plot_results(model, dosemap, ax):
    vscale = {
        "nSV": 1e6,
        "uSv": 1e3,
        "mSv": 1,
        "Sv": 1e-3,
    }[model.plot_style.DisplayUnits]
    data = dosemap * vscale
    
    ax.imshow(model.floor_plan.image, extent=model.floor_plan.extent)

    plotting.plot_dosemap(ax, model, data)    
    plotting.plot_contours(ax, model, data)
    plotting.plot_walls(ax, model)
    #plotting.plot_sources(ax, model)    
    #plotting.plot_critical_points(ax, model)


if __name__ == "__main__":
    
    project.match_extent_to_floor_plan()
    
    print("Running Radtracer, stand-alone")
    start = time.time()
    radtracer_dose_map = project.get_radtracer_dose_map(mp=True)
    print(time.time()-start)
    
    print("Running Radtracer, using worker processes")
    start = time.time()
    with dosemapper.Dosemapper() as dm:
        radtracer_dose_map = dm.get_dosemap(project)
    print(time.time()-start)
    #exit()
    
    print("Running pyShield")
    pyshield_dose_map = project.get_pyshield_dose_map()
  
    project.plot_style.Legend = False
    fig, axx = plt.subplots(1,2)
    
    #dm = model.get_pyshield_dose_map()
    
    plot_results(project, pyshield_dose_map, axx[0])    
    

    #dm = project.get_radtracer_dose_map()
    plot_results(project, radtracer_dose_map, axx[1])    
    plt.show()
