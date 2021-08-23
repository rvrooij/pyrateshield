import time
import numpy as np
import copy
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
import matplotlib.pyplot as plt
from pyrateshield.model import Plotstyle
from pyrateshield.model_items import Wall, CriticalPoint, SourceNM, SourceCT, SourceXray
from pyrateshield import labels

STYLE = Plotstyle()

from pyrateshield.gui.mpl_view import Mouse


            
            
class MplController():
    # previewLine = None;
    # coordinate = QtCore.pyqtSignal(list)
    # picker = QtCore.pyqtSignal(list)
    _scale_line = None
    _scale_line_formatting = {'linewidth': 2, 'color': 'yellow', 'marker': '|', 'markersize': 18, 'markerfacecolor': 'black', 'markeredgecolor': 'black'}

    _origin_point = None
    _origin_point_formatting = {'marker': '+', 'color': 'red', 'markersize': 18}

    def __init__(self, dosemapper=None, view=None, model=None):
        self.dosemapper = dosemapper
        self.view = view
        self.model = model
        self.mouse = Mouse(self.view.canvas)
        self.view.canvas.mpl_connect('pick_event', self.pick_event)
        self.set_callbacks()
        self.model_to_mpl = {}
        self.mpl_to_model = {}
        self.pick = True
        
    def set_callbacks(self):
        # button callbacks
        button = self.view.buttons[self.view.dose_map_button_label]
        button.clicked.connect(self.show_dose_map)
        
        button = self.view.buttons[self.view.refresh_button_label]
        button.clicked.connect(self.refresh)
        
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        self._model = model
        self.view.clear()
    
        
    @property
    def origin_point(self):
        if self._origin_point is None:
            self._origin_point = self.get_origin_point()
        return self._origin_point
            
    def get_origin_point(self):
        fm = self._origin_point_formatting
        return self.axes.plot(0, 0, **fm)[0] # origin always at 0,0
        
        
    @property
    def axes(self):
        return self.view.canvas.ax
        
    
    
    @property
    def scale_line(self):
        if self._scale_line is None:
            self._scale_line = self.get_scale_line()
        return self._scale_line
    
    def remove_scale_line(self):
        if self._scale_line is not None:
            self._scale_line.remove()
            self._scale_line = None
    
    def get_scale_line(self):
        if self.model.floor_plan.scale_vertices_pixels is None:
            self.model.floor_plan.scale_vertices_pixels = [[0, 0], [0, 0]]
            
        vv = self.model.floor_plan.scale_vertices_cm
        
        line = self.axes.plot([vv[0][0], vv[1][0]], [vv[0][1], vv[1][1]],
                              **self._scale_line_formatting)[0]
            
            
        return line
        
    def plot(self):
        self.plot_floor_plan()
        
        items = self.model.sources_ct + self.model.sources_nm\
            +self.model.sources_xray + self.model.walls \
                + self.model.critical_points
        
        for item in items:
            self.new_item(item, draw=False)
        
        origin = self.model.floor_plan.origin_cm
        if origin[0] != 0 or origin[1] != 0:
            self._origin_point = self.get_origin_point()
            
        if self.model.floor_plan.pixel_size_method == labels.MEASURED:
            self._scale_line = self.get_scale_line()
        else:
            self.remove_scale_line()
                
        self.view.update()

            
    def new_item(self, item, draw=True):
        if isinstance(item, Wall):
            mpl_object = self.plot_wall(item)
        elif isinstance(item, SourceNM):
            mpl_object =self.plot_source(item, color='g')
        elif isinstance(item, SourceCT):
            mpl_object =self.plot_source(item, color='b')
        elif isinstance(item, SourceXray):
            mpl_object =self.plot_source(item, color='r')
        elif isinstance(item, CriticalPoint):
            mpl_object =self.plot_critical_point(item)
            
        self.model_to_mpl[item] = mpl_object
        self.mpl_to_model[mpl_object] = item
        if draw:
            self.view.update()
            
    def delete_item(self, item):
        self.mpl_to_model.pop(self.model_to_mpl[item])
        self.model_to_mpl.pop(item).remove()
        
        self.view.update()
    
    def update_item(self, item):
        if isinstance(item, Wall):
            # color of shielding, linewidth, line style and position can change dynamically
            self.update_wall(item, self.model_to_mpl[item])
        if isinstance(item, (SourceCT, SourceXray, SourceNM, CriticalPoint)):
            # just change position, nothing else will change
            mpl = self.model_to_mpl[item]
            mpl.set_position(item.position)
            
        self.view.update()
            
    def update_wall(self, model, mpl):
        shielding = self.model.get_shielding_by_name(model.shielding)
            
        if shielding is None:
            fm = {'color': 'k', 'linewidth': 3, 'linestyle': '--'}
        else:
            fm = {"color": shielding.color, "lw": shielding.linewidth,
                  'linestyle': '-'}
        
        fm['xdata'] = (model.vertices[0][0], model.vertices[1][0])
        fm['ydata'] = (model.vertices[0][1], model.vertices[1][1])
        
        mpl.update(fm)


    def pick_event(self, event):
        if self.pick is False:
            return

        if event.artist not in self.mpl_to_model.keys():
            raise ValueError
        else:
            self.view.pick.emit(self.mpl_to_model[event.artist])
        
    def refresh(self):
        self.view.clear()
        self.plot()
        self.view.update()
        
    

        
    def plot_floor_plan(self):
        self.view.canvas.ax.imshow(self.model.floor_plan.image, 
                                   extent=self.model.floor_plan.extent)
        
    @staticmethod
    def text_label(index):
        # Convert index to excel-like column notation: A, B, ..., Z, AA, AB, ... etc
        string = ""
        index += 1
        while index > 0:
            index, remainder = divmod(index-1, 26)
            string = chr(65 + remainder) + string
        return string
    
    def plot_critical_point(self, critical_point):
        index = self.model.critical_points.index(critical_point) + 1

        x, y = critical_point.position
        label = self.text_label(index)
        bbox = dict(boxstyle="round", ec='k', fc='w')
        text = self.view.canvas.ax.text(x, y, 
                                        label, color='r',
                                        verticalalignment='center',
                                        picker=True,
                                        bbox=bbox)
        return text
            
    def plot_wall(self, wall):
        shielding = self.model.get_shielding_by_name(wall.shielding)
            
        if shielding is None:
            fm = {'color': 'k', 'linewidth': 3, 'linestyle': '--'}
        else:
            fm = {"color": shielding.color, "lw": shielding.linewidth}
        
        vertices_cm = np.array(wall.vertices)

        
        
        line = self.view.canvas.ax.plot(vertices_cm[:, 0], 
                                        vertices_cm[:, 1], "-", 
                                        picker=True, 
                                        pickradius=5, **fm)
        return line[0]

    def plot_source(self, source, color = 'k', index=0):
        if isinstance(source, SourceNM):
            index = self.model.sources_nm.index(source)
        elif isinstance(source, SourceCT):
            index = self.model.sources_ct.index(source)
        elif isinstance(source, SourceXray):
            index = self.model.sources_xray.index(source)
            
        x, y = source.position
        bbox = dict(boxstyle="round", ec='k', fc='w')
    
        text = self.view.canvas.ax.text(x, y, index+1, color=color,
                                        horizontalalignment='center', 
                                        verticalalignment='center',
                                        picker=True,
                                        bbox=bbox)
        return text
   
    def show_dose_map(self):
        start = time.time()
        dose_map = self.dosemapper.get_dosemap(self.model)   
        end = time.time()
        
        exec_time = round(end-start, 2)
        print(f'Dosemap calculated in {exec_time}s')
        
        #dose_map = self.model.get_dose_map()

        
        extent = self.model.dose_map.extent
        
        cmap = copy.copy(get_cmap(STYLE.ColorMapName))
        
        if STYLE.ColorMapAlphaGradient:
            alphas = np.linspace(0, 1, cmap.N)
            cmap._init()
            cmap._lut[:len(alphas), -1] = alphas
        cmap.set_under(alpha=0)

        if STYLE.ColorMapAlphaLogScale:
            kwargs = {"norm": LogNorm(vmin=STYLE.ColorMapMin, vmax=STYLE.ColorMapMax)}
        else:
            kwargs = {"vmin": STYLE.ColorMapMin, "vmax": STYLE.ColorMapMax}

        self.view.canvas.ax.imshow(dose_map, cmap=cmap, extent=extent, alpha=STYLE.ColorMapAlpha,
                              interpolation="bilinear", **kwargs)  # nearest bilinear bicubic

        levels, colors, linestyles, linewidths = list(map(list, zip(*STYLE.ContourLines)))
        CS = self.view.canvas.ax.contour(dose_map, extent=extent, levels=levels, 
                                    colors=colors, linestyles=linestyles,
                                linewidths=linewidths, origin="upper")
        
        h,_ = CS.legend_elements()
        leg = self.view.canvas.ax.legend(h, levels, handlelength=3, 
                                          title="Contours [mSv]", 
                                          framealpha=0.5)
        self.view.canvas.ax.add_artist(leg)
        self.view.update()
        
            
            
        
        
