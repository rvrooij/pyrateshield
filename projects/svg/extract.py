"""
Helper script to convert an SVG file into pyrateshield input

Rob van Rooij
"""


import os
import numpy as np
from .parse_svg import get_contents, plot_items
from matplotlib.colors import get_named_colors_mapping
import matplotlib.transforms
import matplotlib.pyplot as plt
import matplotlib.patches as patches


def walls_and_floorplan(svg_path, floor_plan_path, scale, bounds=None, dpi=200, shieldings={}):
    text_items, wall_items, image_items, svg_bounds = get_contents(svg_path)
    
    print("Specify bounds: None, 'auto' or (xmin,ymin,xmax,ymax). None: full image, 'auto': crop around walls")    
    
    fig, ax = plt.subplots()    
    plot_items(ax, text_items, wall_items, image_items, svg_bounds)
    ax.set_xlim(svg_bounds[0], svg_bounds[2])
    ax.set_ylim(svg_bounds[1], svg_bounds[3])
    
    pt_to_cm = lambda pt: round(pt * 25.4/72 / 10 / scale) # 72pt=25.4mm, 10mm=1cm
    
    colormap = get_named_colors_mapping()
    inv_colormap = {v.lower(): k for k, v in colormap.items() if isinstance(v, str)}
    
    walls = []
    xmin, ymin, xmax, ymax = np.inf, np.inf, -np.inf, -np.inf        
    for PX, PY, closed, sc, fc, strokewidth in wall_items:
        xmin = min(min(PX), xmin)
        ymin = min(min(PY), ymin)
        xmax = max(max(PX), xmax)
        ymax = max(max(PY), ymax)
        
        PX = [pt_to_cm(x) for x in PX]
        PY = [pt_to_cm(x) for x in PY]

        if fc and not sc:
            # Probably a rectangle
            sc = fc

        if sc:    
            if closed:
                PX.append(PX[0]); PY.append(PY[0])

            for i in range(len(PX)-1):
                rgb_hex = '#%02x%02x%02x'%tuple(int(255*c) for c in sc[:3])
                if rgb_hex in inv_colormap:
                    color = inv_colormap[rgb_hex]
                else:
                    color = rgb_hex
                
                wall = {
                    "Shielding": color,
                    "Vertices": [[PX[i], PY[i]], [PX[i+1], PY[i+1]]]
                    }
                walls.append(wall)

    if bounds is None:
        bounds = svg_bounds[:]
    elif isinstance(bounds, str) and bounds.lower() == "auto":
        margin = 0.1 * max(xmax-xmin, ymax-ymin)
        bounds = [round(int(x)) for x in [xmin-margin, ymin-margin, xmax+margin, ymax+margin]]
    elif len(bounds) == 4 and all(isinstance(x, (int, float)) for x in bounds):
        pass
    else:
        raise ValueError("Bounds must be a tuple (xmin,ymin,xmax,ymax), or 'auto' or None. Got: {}".format(bounds))
    print("Using bounds:", bounds)
    
    rect = patches.Rectangle((bounds[0], bounds[1]),bounds[2]-bounds[0],bounds[3]-bounds[1],linewidth=1,edgecolor='k',facecolor='none')
    ax.add_patch(rect)
    plt.show()
       
    for (img, extent, mat) in image_items:
        fig = plt.figure()
        
        w_pt = bounds[2]-bounds[0]
        h_pt = bounds[3]-bounds[1]
        
        w_inch = w_pt / 72
        h_inch = h_pt / 72
                
        fig.set_size_inches((w_inch, h_inch))
        ax = plt.Axes(fig, [0., 0., 1., 1.])
        ax.set_axis_off()
        fig.add_axes(ax)
        
        tr = matplotlib.transforms.Affine2D(mat)
        ax.imshow(img, interpolation='bilinear', extent=extent, transform=tr+ax.transData)
        ax.set_xlim(bounds[0], bounds[2])
        ax.set_ylim(bounds[1], bounds[3])
        
        plt.savefig(floor_plan_path, dpi=dpi)

    return walls
