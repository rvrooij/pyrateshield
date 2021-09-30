import time
import numpy as np
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from pyrateshield.model import Plotstyle
from pyrateshield.model_items import Wall, CriticalPoint, SourceNM, SourceCT, SourceXray
from pyrateshield import labels
from pyrateshield.gui import styles


DOSEMAP_STYLE = Plotstyle()


from pyrateshield.gui.mpl_view import Mouse


            
class MplItems():
    origin_point = None
    scale_line = None
    
    selected_item = None
    
    
    
    def __init__(self, model=None, axes=None, mouse=None):
        if model is None:
            raise ValueError()
        
        
        self.model = model
        self.axes = axes
        self.reset()
        self.pick = True
        self.mouse = mouse
        
        
   
        
    def deselect_item(self, model_item):
        mpl_item = self.model_to_mpl(model_item)
        
        normal_style = styles.STYLES[model_item.label][styles.NORMAL]
        
        mpl_item.update(normal_style)
        
        self.draw()
        
    def move_item(self, model_item, position):
        if isinstance(model_item, Wall):
            return        
        
        model_item.position[0] = position[0]
        model_item.position[1] = position[1]
        
        self.update_item(model_item)
    
    def mouse_release(self):
        print('mouse_release!')
        self.mouse.move.disconnect()
        self.mouse.release.disconnect()
        
    def select_wall_marker(self, marker):
        index = self.wall_markers.index(marker)
        wall = self.selected_item
        callback = lambda event: self.move_wall(wall, index, event)
        print('Wall marker selected!')
        self.mouse.move.connect(callback)
        self.mouse.release.connect(self.mouse_release)


    def move_wall(self, wall, index, position):
        print(f'Moving wall {index}, {position}, {wall.vertices}')
        self.wall_markers[index].set_xdata(position[0])
        self.wall_markers[index].set_ydata(position[1])
        
        
        
        wall.vertices[index] = position
        self.update_wall(wall)
        

    def select_item(self, model_item):
        if model_item is self.selected_item:
            print('connection mouse!')
            self.mouse.move.connect(lambda event: self.move_item(model_item, event))
            self.mouse.release.connect(self.mouse_release)
            return
        
        if isinstance(model_item, Wall) and model_item is not self.selected_item:
            
            if len(self.wall_markers) == 0:
                self.wall_markers = [self.axes.plot((0,0),  picker=True)[0], 
                                     self.axes.plot((0, 0), picker=True)[0]]
            else:
                self.wall_markers[0].set_visible(True)
                self.wall_markers[1].set_visible(True)
            
                
            self.wall_markers[0].set_data(model_item.vertices[0])
            self.wall_markers[1].set_data(model_item.vertices[1])
            
            selected_style = styles.STYLES[model_item.label][styles.SELECTED]
            shielding = self.model.get_shielding_by_name(model_item.shielding)
            
            selected_style['color'] = shielding.color
            
            
            self.wall_markers[0].update(selected_style)
            self.wall_markers[1].update(selected_style)
        else:
            if len(self.wall_markers) > 0:
                self.wall_markers[0].set_visible(False)
                self.wall_markers[1].set_visible(False)

            mpl_item = self.model_to_mpl(model_item)
            
            selected_style = styles.STYLES[model_item.label][styles.SELECTED]
            if len(selected_style) > 0:
                mpl_item.update(selected_style)
            
        if self.selected_item is not None:
            self.deselect_item(self.selected_item)
        
        self.selected_item = model_item
        
        self.draw()
        
    @property
    def canvas(self):
        return self.axes.figure.canvas

    def draw(self):
        self.canvas.draw_idle()
        
    def show_origin(self, _show=True):
        if self.origin_point is None:
            fm = styles[labels.ORIGIN_CM]
            self.origin_point = self.axes.plot(0, 0, **fm)[0]
        self.origin_point.set_visible(_show)
        self.draw()
            
    def hide_origin(self):
        self.show_origin(_show=False)
        
        
         
    def show_scale(self, _show=True):
        if self.scale_line is None:
            vv = self.model.floor_plan.scale_vertices_cm
            fm = styles[labels.PIXEL_SIZE_CM]
            
            self.scale_line = self.axes.plot([vv[0][0], vv[1][0]], 
                                             [vv[0][1], vv[1][1]],
                                             **fm)
        self.scale_line.set_visible(_show)
        self.draw()
        
    def hide_scale(self):
        self.show_scale(False)
    
    def reset(self):
        self.scale_line = None
        self.origin_point = None
        self.items = {}
        
        for label in [labels.SOURCES_CT, 
                      labels.SOURCES_XRAY, 
                      labels.SOURCES_NM,
                      labels.CRITICAL_POINTS]:
            self.items[label] = {}
        self.wall_markers = []
        self.walls = []
            
    def mpl_to_model(self, mpl_item):
        model_item = None
        if mpl_item in self.walls:
            return self.model.walls[self.walls.index(mpl_item)]
    
        for items in self.items.values():
            if mpl_item in items.values():
                # reverse dict look up
                model_item = list(items.keys())[list(items.values()).index(mpl_item)]
                
        if model_item is None:
            raise ValueError('Item not found!')
        return model_item
    
    def model_to_mpl(self, model_item):
        if model_item in self.model.walls:
            return self.walls[self.model.walls.index(model_item)]
        
        mpl_item = None
        for key, items in self.items.items():
            if model_item in items.keys():
                mpl_item = items[model_item]
        
        if mpl_item is None:
            raise ValueError('Item not found!')

        return mpl_item        
                
    def plot(self):
        print('plotting items!')
        
        items = self.model.sources_ct + self.model.sources_nm\
            + self.model.sources_xray + self.model.critical_points \
                + self.model.walls
                
        for item in items:
           self.plot_item(item)
           
    
                
    def delete_item(self, model_item):
        mpl_item = self.model(model_item)
        mpl_item.remove()
        
        for items in self.items.values():
            if model_item in items.keys():
                items.pop(model_item)
                model_item = None
        
        if model_item is not None:
            raise RuntimeError('Removing failed!')
            
            
    def update_item(self, model_item):
        if isinstance(model_item, Wall):
            # color of shielding, linewidth, line style and position can change dynamically
            self.update_wall(model_item)
        if isinstance(model_item, (SourceCT, SourceXray, SourceNM, CriticalPoint)):
            # just change position, nothing else will change
            mpl_item = self.model_to_mpl(model_item)
            mpl_item.set_xdata(model_item.position[0])
            mpl_item.set_ydata(model_item.position[1])
            
        self.draw()
        
    def update_wall(self, model_item):
        mpl_item = self.model_to_mpl(model_item)
        
        shielding = self.model.get_shielding_by_name(model_item.shielding)
            
        
        fm = styles.STYLES[labels.SHIELDING][styles.DEFAULT]
       
        fm['color'] = shielding.color
        fm['linewidth'] = shielding.linewidth
    
    
    
        fm['xdata'] = (model_item.vertices[0][0], model_item.vertices[1][0])
        fm['ydata'] = (model_item.vertices[0][1], model_item.vertices[1][1])
        
        mpl_item.update(fm)
        
        if model_item is self.selected_item:
            self.wall_markers[0].set_xdata(fm['xdata'][0])
            self.wall_markers[0].set_ydata(fm['ydata'][0])
            self.wall_markers[1].set_xdata(fm['xdata'][1])
            self.wall_markers[1].set_ydata(fm['ydata'][1])
            
            
        self.draw()
            
        
        
    def new_item(self, model_item):
        self.plot_item(model_item)
        
    def plot_item(self, model_item):
        if isinstance(model_item, Wall):
            self.plot_wall(model_item)
        else:
            style = styles.STYLES[model_item.label]
            fm = {**style[styles.NORMAL], **style[styles.DEFAULT]}
    
            x, y = model_item.position
    
            mpl_item = self.axes.plot(x, y, picker=True, **fm)[0]
    
            self.items[model_item.label][model_item] = mpl_item
            self.draw()
            
    def plot_wall(self, wall):
        shielding = self.model.get_shielding_by_name(wall.shielding)
            
        
        fm = styles.STYLES[labels.WALLS][styles.DEFAULT]
        fm['color'] = shielding.color
        fm['linewidth'] = shielding.linewidth
           
        vertices_cm = np.array(wall.vertices)

        
        line = self.axes.plot(vertices_cm[:, 0], vertices_cm[:, 1],
                              picker=True, **fm)[0]
        
        self.walls += [line]
        

        self.draw()


    
        
    

            
            
class MplController():
    # previewLine = None;
    # coordinate = QtCore.pyqtSignal(list)
    # picker = QtCore.pyqtSignal(list)
    _dosemap_image = None
    _floorplan_image = None
    
    _scale_line = None
    _origin_point = None
    
    _model = None
    

    def __init__(self, dosemapper=None, view=None, model=None):
        self.dosemapper = dosemapper
        self.view = view
        self.mouse = Mouse(self.view.canvas)
        self.mpl_items = MplItems(model=model, axes=self.axes, mouse=self.mouse)
        self.model = model
        
        
        
    
        
    
        self.pick = True
        
        self.set_callbacks()
        

        
        
    def pick_event(self, event):
        if self.pick is False:
            return
        
        self._pick_data = event
        mpl_item = event.artist
        
        
        if mpl_item in self.mpl_items.wall_markers:
            self.mpl_items.select_wall_marker(mpl_item)
            model_item = self.mpl_items.selected_item
        else:
            model_item = self.mpl_items.mpl_to_model(mpl_item)
        
            self.mpl_items.select_item(model_item)
        
        self.view.pick.emit(model_item)
        
        
        
    def set_callbacks(self):
        # button callbacks
        button = self.view.buttons[self.view.dose_map_button_label]
        button.clicked.connect(self.show_dosemap)
        
        button = self.view.buttons[self.view.refresh_button_label]
        button.clicked.connect(self.refresh)
        
        self.axes.figure.canvas.mpl_connect('pick_event', self.pick_event)
        
    @property
    def dosemap_image(self):
        if self._dosemap_image is None:
            self._dosemap_image = self.axes.imshow(((0,0), (0,0)))
        return self._dosemap_image
    
    @property
    def floorplan_image(self):
        if self._floorplan_image is None:
            self._floorplan_image = self.axes.imshow(((0,0), (0,0)))
        return self._floorplan_image
        
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        self._model = model
        self.clear()
        
    def clear(self):
        self.view.clear()
        self.mpl_items.reset()
        self._dosemap_image = None
        self._floorplan_image = None
    
    @property
    def axes(self):
        return self.view.canvas.ax

    def plot(self):
        print('plotting!')
        self.plot_floor_plan()
        
        self.mpl_items.plot()
        
        # items = self.model.sources_ct + self.model.sources_nm\
        #     +self.model.sources_xray + self.model.walls \
        #         + self.model.critical_points
        
        # for item in items:
        #     self.new_item(item, draw=False)
        
        # self._origin_point = self.get_origin_point()
            
        # if self.model.floor_plan.pixel_size_method == labels.MEASURED:
        #     self._scale_line = self.get_scale_line()
        # else:
        #     self.remove_scale_line()
                
        
            
        
    def refresh(self):
        self.clear()
        self.plot()
        
    def plot_floor_plan(self):
        self.floorplan_image.set_data(self.model.floor_plan.image)
        self.floorplan_image.set_extent(self.model.floor_plan.extent)
        self.view.update()
        
        
        
    
    def plot_dosemap(self, dosemap):
        
        extent = self.model.dose_map.extent
        self.dosemap_image.set_data(dosemap)
        self.dosemap_image.set_extent(extent)
        
        clines = list(map(list, zip(*DOSEMAP_STYLE.ContourLines)))
        
        levels, colors, linestyles, linewidths = clines
        CS = self.view.canvas.ax.contour(dosemap, extent=extent, levels=levels, 
                                    colors=colors, linestyles=linestyles,
                                    linewidths=linewidths, origin="upper")
        
        h,_ = CS.legend_elements()
        
        leg = self.view.canvas.ax.legend(h, levels, handlelength=3, 
                                          title="Contours [mSv]", 
                                          framealpha=0.5)
        
        self.view.canvas.ax.add_artist(leg)
        self.view.update()
       
        
        
    def style_dosemap(self):
        mpl_im = self.dosemap_image
        
        cmap = get_cmap(DOSEMAP_STYLE.ColorMapName)
        if DOSEMAP_STYLE.ColorMapAlphaGradient:
            alphas = np.linspace(0, 1, cmap.N)
            cmap._init()
            cmap._lut[:len(alphas), -1] = alphas
            
        cmap.set_under(alpha=0)
        
        mpl_im.set_cmap(cmap)
        mpl_im.set_alpha(DOSEMAP_STYLE.ColorMapAlpha)
        mpl_im.set_clim([DOSEMAP_STYLE.ColorMapMin, DOSEMAP_STYLE.ColorMapMax])
        mpl_im.set_norm(LogNorm(vmin=DOSEMAP_STYLE.ColorMapMin, 
                                vmax=DOSEMAP_STYLE.ColorMapMax))
        
        self.view.update()
   
    def get_dosemap(self):
        
        
        # when no sources are defined prevent crash by doing nothing
        if (len(self.model.sources_ct) + len(self.model.sources_nm)\
            + len(self.model.sources_xray)) == 0:
            return
        
        start = time.time()
        dosemap = self.dosemapper.get_dosemap(self.model)   
        end = time.time()
        
        exec_time = round(end-start, 2)
        print(f'Dosemap calculated in {exec_time}s')
        return dosemap
        
        
    def show_dosemap(self):
        dosemap = self.get_dosemap()
        self.plot_dose_map(dosemap)
        self.style_dosemap()

        
        
        

            
            
        
        
