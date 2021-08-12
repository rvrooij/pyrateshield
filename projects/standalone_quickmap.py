import os
import copy
import pyrateshield
from pyrateshield.quickmap.dosemap import get_dosemap
from pyrateshield.gui.layout import Layout
import imageio
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
import time

def get_extent(shape, pixelsize_cm, origin_cm):
    """ Return boundaries of the image in physical coordinates """
    extent_pixels = (0, shape[1], 0, shape[0])
    extent_cm = (extent_pixels[0]*pixelsize_cm - origin_cm[0],
                 extent_pixels[1]*pixelsize_cm - origin_cm[0],
                 extent_pixels[2]*pixelsize_cm - origin_cm[1],
                 extent_pixels[3]*pixelsize_cm - origin_cm[1])
    return extent_cm
    
def main():
    ### Initialize constants and load layout
    this_folder = os.path.dirname(os.path.realpath(__file__))
    project_folder = os.path.join(this_folder, "Project")
    layoutfilename = os.path.join(this_folder, "Project", "layout.yml")

    constantfilename = os.path.join(os.path.dirname(pyrateshield.__file__), "constants.yml")

    layout = Layout(constantfilename)
    layout.import_yaml(layoutfilename)


    ### Load the floorplan and run dosemap
    floor_plan = imageio.imread(os.path.join(project_folder, 'floor_plan.png'))
    extent = get_extent(floor_plan.shape, layout.pixelsize_cm, layout.origin_cm)

    x0, x1, y0, y1 = extent
    gridshape = (int(layout.DoseMapGridSize * (y1-y0)/(x1-x0)), int(layout.DoseMapGridSize))
    
    start = time.time()
    dosemap = get_dosemap(layout, extent, gridshape)
    print("Time to run quickmap:", time.time() - start)

    vscale = {
        "nSV": 1e3,
        "uSv": 1,
        "mSv": 1e-3,
        "Sv": 1e-6,
    }[layout.DisplayUnits]
    dosemap *= vscale

    ### Plot results
    fig, ax = plt.subplots()

    ax.imshow(floor_plan, extent=extent)

    theCM = copy.copy(get_cmap(layout.ColorMapName))
    if layout.ColorMapAlphaGradient:
        alphas = np.linspace(0, 1, theCM.N)
        theCM._init()
        theCM._lut[:len(alphas), -1] = alphas
    theCM.set_under(alpha=0)

    if layout.ColorMapAlphaLogScale:
        kwargs = {"norm": LogNorm(vmin=layout.ColorMapMin, vmax=layout.ColorMapMax)}
    else:
        kwargs = {"vmin": layout.ColorMapMin, "vmax": layout.ColorMapMax}

    ax.imshow(dosemap, cmap=theCM, extent=extent, alpha=layout.ColorMapAlpha,
                          interpolation="nearest", **kwargs)

    levels, colors, linestyles, linewidths = list(map(list, zip(*layout.ContourLines)))
    ax.contour(dosemap, extent=extent, levels=levels, colors=colors, linestyles=linestyles,
                           linewidths=linewidths, origin="upper")

    for wall in layout.Walls:
        vertices_cm = np.array(wall.Vertices)
        fmt = {"color": wall.Shielding.Color, "lw": wall.Shielding.Linewidth}
        ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", **fmt)

    for i, source in enumerate(layout.Sources):
        ax.text(source.Position[0], source.Position[1], i, color='k',
                horizontalalignment='center', verticalalignment='center',
                bbox=dict(boxstyle="round", ec='k', fc='w'))
    plt.show()


if __name__ == "__main__":
    main()