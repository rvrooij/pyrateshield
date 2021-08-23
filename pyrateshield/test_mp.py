import numpy as np
import os
import matplotlib.pyplot as plt
import time
import yaml
from pyrateshield.model import Model
from pyrateshield import plotting

from dosemapper import Dosemapper



def plot_results(project, dosemap, ax):
    vscale = {
        "nSV": 1e6,
        "uSv": 1e3,
        "mSv": 1,
        "Sv": 1e-3,
    }[project.plot_style.DisplayUnits]
    data = dosemap * vscale
    
    ax.imshow(project.floor_plan.image, extent=project.floor_plan.extent)

    plotting.plot_dosemap(ax, project, data)    
    plotting.plot_contours(ax, project, data)
    plotting.plot_walls(ax, project)
    plotting.plot_sources(ax, project)    
    plotting.plot_critical_points(ax, project)
    
    
if __name__ == "__main__":
    
    #### Example 1 ###
    IN_FILE = "../example_projects/LargeProject/project.yml"
    with open(IN_FILE) as f:
        project_dict = yaml.safe_load(f)
        
    project = Model.from_dict(project_dict)
    project.floor_plan.filename = os.path.join(os.path.dirname(IN_FILE), 'floor_plan.bmp')
    project.consistency_check()
    project.match_extent_to_floor_plan()
    
    with Dosemapper() as dm:
        '''
        print("n_workers:", dm.n_workers, "\n")
        time.sleep(1)
        print("Go")
        start = time.time()
        dosemap = dm.get_dosemap(project)
        print("Run first time (slower in Windows)", time.time() - start)
        print(dosemap.sum(), "\n")
        
        time.sleep(1)
        print("Go")
        start = time.time()
        dosemap = dm.get_dosemap(project)
        print("Run second time (engine already initialized):", time.time() - start)
        print(dosemap.sum(), "\n")
        
        time.sleep(1)
        print("Go")
        start = time.time()
        dosemap = dm.get_dosemap(project, update_project=False)
        print("Run third time (without updating project):", time.time() - start)
        print(dosemap.sum(), "\n")
        
        if 0:
            project.plot_style.Legend = False
            fig, ax = plt.subplots()
            plot_results(project, dosemap, ax)
            plt.show()
        
        print("n_workers:", dm.n_workers)
        print("Setting n_workers to 1")
        dm.set_workers(1)
        print("n_workers:", dm.n_workers, "\n")
                
        '''
        
        from pyrateshield.radtracer import dosemap
        #### Example 2 ###
        IN_FILE = "../example_projects/SmallProject/test_model_in.yml"
        with open(IN_FILE) as f:
            project_dict = yaml.safe_load(f)
            
        project = Model.from_dict(project_dict)
        project.consistency_check()
        
        for source in project.sources_nm:
            dosemap.pointdose_single_source(source, project)
        
        exit()
    
        time.sleep(1)
        print("Go")
        start = time.time()
        dosemap = dm.get_dosemap(project)
        print("Run different project:", time.time() - start)
        print(dosemap.sum())

        if 0:
            project.plot_style.Legend = False
            fig, ax = plt.subplots()
            plot_results(project, dosemap, ax)
            plt.show()
    

