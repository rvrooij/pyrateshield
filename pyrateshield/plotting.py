import numpy as np
import copy
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D
from matplotlib.text import Text
from matplotlib.legend import Legend
from matplotlib.legend_handler import HandlerBase


class TextHandlerB(HandlerBase):
    def create_artists(self, legend, text ,xdescent, ydescent,
                        width, height, fontsize, trans):
        tx = Text(width/2.,height/2, text, fontsize=fontsize,
                  ha="center", va="center", fontweight="bold")
        return [tx]

Legend.update_default_handler_map({str : TextHandlerB()})


class Formatter(object):
    def __init__(self, im, origin_cm, pixsize_cm, display_units):
        self.im = im
        self.origin_cm = origin_cm
        self.pixsize_cm = pixsize_cm
        self.display_units = display_units
    def __call__(self, x_cm, y_cm):
        x_pix = int( (x_cm + self.origin_cm[0]) / self.pixsize_cm )
        y_pix = int( (y_cm + self.origin_cm[1]) / self.pixsize_cm)
        if x_pix < 0 or y_pix < 0 or x_pix >= self.im.shape[1] or y_pix >= self.im.shape[0]:
            return ""
        z = self.im[y_pix, x_pix]        
        return 'x={:.1f} cm, y={:.1f} cm, z={:.02f} {}'.format(x_cm, y_cm, z, self.display_units)


def critical_point_label(i):
    # Convert index to excel-like column notation: A, B, ..., Z, AA, AB, ... etc
    string = ""
    i += 1
    while i > 0:
        i, remainder = divmod(i-1, 26)
        string = chr(65 + remainder) + string
    return string


def plot_dosemap(ax, model, data):
    style = model.plot_style
    theCM = copy.copy(get_cmap(style.ColorMapName))
    if style.ColorMapAlphaGradient:
        alphas = np.linspace(0, 1, theCM.N)
        theCM._init()
        theCM._lut[:len(alphas), -1] = alphas
    theCM.set_under(alpha=0)

    if style.ColorMapAlphaLogScale:
        kwargs = {"norm": LogNorm(vmin=style.ColorMapMin, vmax=style.ColorMapMax)}
    else:
        kwargs = {"vmin": style.ColorMapMin, "vmax": style.ColorMapMax}
        
    ax.imshow(data, cmap=theCM, extent=model.dose_map.extent, alpha=style.ColorMapAlpha,
                          interpolation="bilinear", **kwargs)
    
    x0, x1, y0, y1 = model.dose_map.extent
    ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], "k:")


def plot_contours(ax, model, data):
    style = model.plot_style
    levels, colors, linestyles, linewidths = list(map(list, zip(*style.ContourLines)))

    CS = ax.contour(data, extent=model.dose_map.extent, levels=levels, colors=colors, linestyles=linestyles, linewidths=linewidths, origin="upper")
    
    if style.Legend:
        h,_ = CS.legend_elements()
        leg = ax.legend(h, ["%s %s"%(lvl, style.DisplayUnits) for lvl in levels], bbox_to_anchor=(1.05,1), loc="upper left", handlelength=3, title="Contours")
        ax.add_artist(leg)


def plot_walls(ax, model):
    #Create Legend
    legend_shielding = []
    shielding_dict = model.shielding_dict
    shieldings_present = set(shielding_dict[wall.shielding] for wall in model.walls)
    for shielding in shieldings_present:      
        legend_shielding.append(Line2D([0], [0], color=shielding.color, lw=shielding.linewidth, label=shielding.name) )

    if model.plot_style.Legend:
        leg = ax.legend(handles=legend_shielding, bbox_to_anchor=(-0.1,1), loc="upper right", handlelength=2, title="Shielding")
        ax.add_artist(leg)
    
    #Plot walls
    shielding_dict = model.shielding_dict
    for wall in model.walls:
        vertices_cm = np.array(wall.vertices)
        shielding = shielding_dict[wall.shielding]
        ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", color=shielding.color, lw=shielding.linewidth)


def plot_sources(ax, model): 
    handles = []
    labels = []
    all_sources = model.sources_nm + model.sources_ct + model.sources_xray
    for i, source in enumerate(all_sources):
        i_src = str(i+1)
        t = ax.text(source.position[0], source.position[1], i_src, color='k',
                    horizontalalignment='center', verticalalignment='center',
                    bbox=dict(boxstyle="round", ec='k', fc='w'))
        handles.append(str(i_src))    
        labels.append(source.name)
    
    if model.plot_style.Legend:
        leg = ax.legend(handles=handles, labels=labels, bbox_to_anchor=(-0.1,0), loc="lower right", title="Sources")
        ax.add_artist(leg)


def plot_critical_points(ax, model):
    handles = []
    labels = []
    for i, crit in enumerate(model.critical_points):
        label = critical_point_label(i)
        t = ax.text(crit.position[0], crit.position[1], label, color='r',
                horizontalalignment='center', verticalalignment='center',
                bbox=dict(boxstyle="round", ec='k', fc='w'))
        handles.append(label)    
        labels.append(crit.name)
    
    if model.plot_style.Legend:
        leg = ax.legend(handles=handles, labels=labels, bbox_to_anchor=(1.05,0), loc="lower left", title="Critical Points")
        ax.add_artist(leg)

