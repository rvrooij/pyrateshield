import os
import pyrateshield
from pyrateshield.quickmap import dosemap
from pyrateshield.gui.layout import Layout
import imageio
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

from PIL import Image


def get_extent(imshape, pixel_size=1, origin=None):
    """
    Extent met (0, 0) links onder. Volgens mij is in pyrateshield (0, 0) nu
    linksboven gedefinieerd.

    pixel_size: cm/pixel
    origin (x cm, y cm)


    """
    if origin is None:
        origin = (0, 0)

    # left, right, bottom, top
    # Let op origin is in x, y maar imshape is in y, x
    return (-origin[0],
            imshape[1] * pixel_size - origin[0],
            -origin[1],
            imshape[0] * pixel_size - origin[1])
            

this_folder = os.path.dirname(os.path.realpath(__file__))
project_folder = os.path.join(this_folder, "Project")
layoutfilename = os.path.join(this_folder, "Project", "layout.yml")

constantfilename = os.path.join(os.path.dirname(pyrateshield.__file__), "constants.yml")

layout = Layout(constantfilename)
layout.import_yaml(layoutfilename)
        

floor_plan = imageio.imread(os.path.join(project_folder, 'floor_plan.png'))

extent = get_extent(floor_plan.shape, pixel_size=layout.pixelsize_cm, origin=layout.origin_cm)

dosemap = dosemap.get_dosemap(layout, extent)


# Nieuw figuur, niet nodig in pyrate shield
fig, ax = plt.subplots()
ax.imshow(floor_plan, extent=extent)
ax.imshow(dosemap, extent=extent, cmap='jet', norm=LogNorm(vmin=1e2, vmax=1e6), alpha=0.3, interpolation="nearest")
for wall in layout.Walls:
    vertices_cm = np.array(wall.Vertices)
    fmt = {"color": wall.Shielding.Color, "lw": wall.Shielding.Linewidth}
    ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", **fmt)
i_src = 0
for i, source in enumerate(layout.Sources):
    ax.text(source.Position[0], source.Position[1], i, color='k',
            horizontalalignment='center', verticalalignment='center',
            bbox=dict(boxstyle="round", ec='k', fc='w'))
plt.show()
