import yaml
import pyshield
from pyrateshield.model import Model
from pyrateshield import plotting
import matplotlib.pyplot as plt

IN_FILE = "test_model_in.yml"
OUT_FILE = "test_model_out.yml"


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
    plotting.plot_sources(ax, model)    
    plotting.plot_critical_points(ax, model)


if __name__ == "__main__":
    with open(IN_FILE) as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    model.consistency_check()
    
    with open(OUT_FILE, "w") as f:
        yaml.dump(model.to_dict(), f, default_flow_style=False)


    dm_pyshield = model.get_pyshield_dose_map()
    dm_radtracer = model.get_radtracer_dose_map()
    
        
    fig, ax = plt.subplots()
    ax.set_title("pyShield")
    plot_results(model, dm_pyshield, ax)    
    
    fig, ax = plt.subplots()
    ax.set_title("Radtracer")
    plot_results(model, dm_radtracer, ax)

    plt.show()
