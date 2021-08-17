import numpy as np
import copy
import matplotlib.pyplot as plt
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


def plot_dosemap(ax, dose_map, extent, conf):        
    theCM = copy.copy(get_cmap(conf["Colormap name"]))
    if conf["Colormap alpha gradient"]:
        alphas = np.linspace(0, 1, theCM.N)
        theCM._init()
        theCM._lut[:len(alphas),-1] = alphas
    theCM.set_under(alpha=0)
    
    if conf["Colormap log scale"]:
        kwargs = {"norm": LogNorm(vmin=conf["Colormap min"], vmax=conf["Colormap max"])}
    else:
        kwargs = {"vmin":conf["Colormap min"], "vmax":conf["Colormap max"]}

    return ax.imshow(dose_map, cmap=theCM, extent=extent, alpha=conf["Colormap alpha"], interpolation="bilinear", origin="lower", **kwargs)#bicubic


def plot_sources(ax, sources):
    handles = []
    labels = []
    i_src = 0
    for modality, sourcelist in sources.items():
        for source in sourcelist:
            i_src += 1
            t = ax.text(source["x [cm]"], source["y [cm]"], i_src, color='k', horizontalalignment='center', verticalalignment='center',
                 bbox=dict(boxstyle="round", ec='k',fc='w'))                 
            handles.append(str(i_src))    
            labels.append(source["Name"])
    leg = ax.legend(handles=handles, labels=labels, bbox_to_anchor=(-0.1,1), loc="upper right", title="Sources")
    ax.add_artist(leg)


def plot_shielding(ax, barriers, shieldings, formatting):
    shield_refs_present = set(b["Shielding"] for b in barriers)
    
    #Create Legend
    legend_shielding = []
    for shield_ref in shield_refs_present:
        fmt = formatting["Shieldings"][shield_ref]

        label_list = [] #In most cases this will be just one item
        for mat in shieldings[shield_ref]:
            label_list.append("%s cm %s"%(mat["Thickness [cm]"], mat["Material"]))
        label = "\n".join(label_list)        
        legend_shielding.append( Line2D([0], [0], color=fmt["color"], lw=fmt["linewidth"], label=label) )

    leg = ax.legend(handles=legend_shielding, bbox_to_anchor=(-0.1,0), loc="lower right", handlelength=2, title="Shielding")
    ax.add_artist(leg)

    #Plot barriers
    for barrier in barriers:
        vertices_cm = np.array(barrier["Vertices"])        
        fmt = formatting["Shieldings"][barrier["Shielding"]]
        ax.plot(vertices_cm[:,0], vertices_cm[:,1], "-", **fmt)
        

def plot_contours(ax, dose_map, extent, lines, units):    
    levels, colors, linestyles, linewidths = list(map(list, zip(*lines)))

    CS = ax.contour(dose_map, extent=extent, levels=levels, colors=colors, linestyles=linestyles, linewidths=linewidths, origin='lower')
    h,_ = CS.legend_elements()

    leg = ax.legend(h, ["%s %s"%(lvl, units) for lvl in levels], bbox_to_anchor=(-0.1,0.5), loc="center right", handlelength=3, title="Contours")
    ax.add_artist(leg)


def critical_point_label(i):
    # Convert index to excel-like column notation: A, B, ..., Z, AA, AB, ... etc
    string = ""
    i += 1
    while i > 0:
        i, remainder = divmod(i-1, 26)
        string = chr(65 + remainder) + string
    return string
    

def plot_results(model, dosemap, style):
    fig, ax = plt.subplots()
    if style.title:
        ax.set_title(style.title)
        
    ax.imshow(model.floor_plan.image, extent=model.floor_plan.extent)
    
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

    vscale = {
        "nSV": 1e3,
        "uSv": 1,
        "mSv": 1e-3,
        "Sv": 1e-6,
    }[style.DisplayUnits]
    data = dosemap * vscale
    
    ax.imshow(data, cmap=theCM, extent=model.dose_map.extent, alpha=style.ColorMapAlpha,
                          interpolation="nearest", **kwargs)

    levels, colors, linestyles, linewidths = list(map(list, zip(*style.ContourLines)))
    ax.contour(data, extent=model.dose_map.extent, levels=levels, colors=colors, linestyles=linestyles,
                           linewidths=linewidths, origin="upper")

    x0, x1, y0, y1 = model.dose_map.extent
    ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], "k:") 

    shielding_dict = model.shielding_dict
    for wall in model.walls:
        vertices_cm = np.array(wall.vertices)
        shielding = shielding_dict[wall.shielding]
        fmt = {"color": shielding.color, "lw": shielding.linewidth}
        ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", **fmt)

    all_sources = model.sources_nm + model.sources_ct + model.sources_xray
    for i, source in enumerate(all_sources):
        ax.text(source.position[0], source.position[1], i, color='k',
                horizontalalignment='center', verticalalignment='center',
                bbox=dict(boxstyle="round", ec='k', fc='w'))
    
    for i, crit in enumerate(model.critical_points):
        ax.text(crit.position[0], crit.position[1], critical_point_label(i), color='r',
                horizontalalignment='center', verticalalignment='center',
                bbox=dict(boxstyle="round", ec='k', fc='w'))
                
    plt.show()


