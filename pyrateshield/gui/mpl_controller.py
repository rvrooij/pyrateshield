import time
import numpy as np
import copy
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from pyrateshield.model import Plotstyle
from pyrateshield.model_items import Wall, Shielding
from pyrateshield.gui.mpl_view import PointClicker, MovePointByMouse
from pyrateshield.gui.mpl_items_controller import MplItemsPlotter,  MplOriginController, MplPixelSizeController, MPLPoint, MPLWall
from matplotlib.backend_bases import MouseButton
from matplotlib.ticker import AutoMinorLocator, MultipleLocator
from pyrateshield import labels
DOSEMAP_STYLE = Plotstyle()


from pyrateshield.gui.mpl_view import Mouse

from pyrateshield import Logger, Observable


LOG_LEVEL = Logger.LEVEL_DEBUG


def lineseg_dists(p, a, b):
    
    # TODO for you: consider implementing @Eskapp's suggestions
    if np.all(a == b):
        return np.linalg.norm(p - a, axis=1)

    # normalized tangent vector
    d = np.divide(b - a, np.linalg.norm(b - a))

    # signed parallel distance components
    s = np.dot(a - p, d)
    t = np.dot(p - b, d)

    # clamped parallel distance
    h = np.maximum.reduce([s, t, np.zeros(len(p))])

    # perpendicular distance component, as before
    # note that for the 3D case these will be vectors
    c = np.cross(p - a, d)

    # use hypot for Pythagoras to improve accuracy
    return np.hypot(h, c)



            
class MplController(Observable):
    # previewLine = None;
    # coordinate = QtCore.pyqtSignal(list)
    # picker = QtCore.pyqtSignal(list)

    _dosemap_image = None
    _contour_lines = None
    _floorplan_image = None
    
    _scale_line = None
    _origin_point = None

    _model = None
    lock_mouse = False
    
    _point_clicker = None
    
    EVENT_PICK_LEFT_CLICK = 'event_pick_left_click'
    EVENT_PICK_RIGHT_CLICK = 'event_pick_right_click'

    def __init__(self, dosemapper=None, view=None, model=None):       
        Observable.__init__(self, log_level=LOG_LEVEL)
        self.dosemapper = dosemapper
        self.view = view

        self.mouse = Mouse(self.view.canvas)
        
        
        self.origin = MplOriginController(model=model.floorplan,
                                          axes=self.axes)
        
        self.pixel_size = MplPixelSizeController(model=model.floorplan,
                                                 axes=self.axes)
        
        self.mpl_items = MplItemsPlotter(model=model, axes=self.axes)
        
        
        # self.mpl_items_selector = MplItemsSelector(items=self.mpl_items,
        #                                            mouse=self.mouse)
        
        self._model = model
    
        self.pick = True
        
        self.set_callbacks()   

        self.connect_model()
        
        self.refresh()
        
        
    def draw(self):        
        self.axes.figure.canvas.draw_idle()
        
    def left_mouse_click(self, position):
        if self.view.toolbar.selected_tool is not None:
            return
        
        PICKRADIUS_POINTS = 100
        T =  self.axes.transData.transform
        PICK_RADIUS_CM = (T([PICKRADIUS_POINTS, 0]) - T([0, 0]))[0]
        
        
        selected_item = self.pick_model_item(position)
        if selected_item is self.model.item_selector.selected_item:
            if isinstance(selected_item, Wall):
                v = np.asarray(selected_item.vertices, dtype=float)
                p = np.asarray(position, dtype=float)
                d = [np.linalg.norm(v[0]-p), np.linalg.norm(v[1]-p)]
                if min(d) < PICK_RADIUS_CM:
                    vertex_index = np.where(d==min(d))[0][0]
                    
                    
                
                
                    MovePointByMouse(mouse=self.mouse, model_item=selected_item,
                                     vertex_index=vertex_index)
        
            elif selected_item is not None:
                MovePointByMouse(mouse=self.mouse, model_item=selected_item)
        elif selected_item is not None:
            self.model.item_selector.select_item(selected_item)
                                 
            
        
        
    def pick_model_item(self, position):
       
        PICKRADIUS_POINTS = 100
        T =  self.axes.transData.transform
        PICK_RADIUS_CM = (T([PICKRADIUS_POINTS, 0]) - T([0, 0]))[0]
        
        p = np.asarray(position, dtype=float)
            
        point_items = [item for item in self.mpl_items.model_items\
                       if item not in self.model.walls]
            
        positions = np.asarray([p.position for p in point_items], dtype=float)
        
        
        if len(positions) > 0:
            positions[:, 0] -= position[0]
            positions[:, 1] -= position[1]
            d = np.linalg.norm(positions, axis=1)
            if np.min(d) < PICK_RADIUS_CM:
                if self.model.item_selector.selected_item in point_items:
                    index = point_items.index(self.model.item_selector.selected_item)
                    if d[index] < PICK_RADIUS_CM:
                        return point_items[index]
                    
                index = np.where(d==np.min(d))[0][0]
                selected_item = point_items[index]
                return selected_item
        
        if len(self.model.walls) > 0:
            d = []
            for wall in self.model.walls:
                v = np.asarray(wall.vertices)
                d += [lineseg_dists(p[None, :], v[0, :], v[1, :])[0]]
            
            if np.min(d) < PICK_RADIUS_CM:
                if isinstance(self.model.item_selector.selected_item, Wall):
                    index = self.model.walls.index(self.model.item_selector.selected_item)
                    if d[index] < PICK_RADIUS_CM:
                        return self.model.item_selector.selected_item
                
                index = np.where(d==np.min(d))[0][0]
                return self.model.walls[index]
                
          
        return None    
        
            

        
 
        
        
        
    def set_callbacks(self):
        # button callbacks
        button = self.view.buttons[self.view.dosemap_button_pyshield_label]
        button.clicked.connect(self.show_dosemap_pyshield)
        
        button = self.view.buttons[self.view.dosemap_button_radtracer_label]
        button.clicked.connect(self.show_dosemap_radtracer)
        
        button = self.view.buttons[self.view.refresh_button_label]
        button.clicked.connect(self.refresh)
        
        #self.axes.figure.canvas.mpl_connect('pick_event', self.pick_event)
        
        self.mouse.connect(self, self.mouse.LEFT_CLICK_EVENT, self.left_mouse_click)
        event = self.view.toolbar.EVENT_TOOLBUTTON_CLICK
        self.view.toolbar.connect(self, event, self.toolbar_callback)
        


        
    @property
    def dosemap_image(self):
        if self._dosemap_image is None:
            self._dosemap_image = self.axes.imshow(((0,0), (0,0)), interpolation="bilinear")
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
        if self.model is model:
            return
        self.disconnect_model()
        self._model = model
        self.connect_model()
        self.refresh()
        
    def connect_model(self):
        callback = self.select_item_callback
        self.model.item_selector.connect(self, 
                                         self.model.item_selector.EVENT_SELECT_ITEM, 
                                         callback)
        self.mpl_items.model = self.model
        
        # callback = self.mpl_items_selector.update_shielding
        # event = self.model.shieldings.EVENT_UPDATE_ITEM
        # self.model.shieldings.connect(self, event, callback)
        
        # callback = self.mpl_items_selector.wall_deleted
        # event = self.model.walls.EVENT_REMOVE_ITEM
        # self.model.walls.connect(self, event, callback)
        
    def select_item_callback(self, item):
        #self.mpl_items_selector.set_selected_item(item)
        self.toggle_delete()
        
    def toggle_delete(self):
        if self.model.item_selector.selected_item is not None:
            self.view.toolbar.button_enabled('delete', True)
        else:
            self.view.toolbar.button_enabled('delete', False)
        
            
    def disconnect_model(self):
        if self.model is None: return
        self.model.disconnect(self)
        self.model.shieldings.disconnect(self)
        
    def clear(self):
        self.axes.cla()
        self.toggle_grid(None)

        self._dosemap_image = None
        self._floorplan_image = None
        self.pixel_size.clear()
        self.origin.clear() 
        #self.mpl_items_selector.clear()
        self.mpl_items.clear()
        
        
    def toggle_grid(self, major_interval):
        self.axes.xaxis.set_ticks_position('none')
        self.axes.yaxis.set_ticks_position('none')
        self.axes.xaxis.set_ticklabels([])
        self.axes.yaxis.set_ticklabels([])
        
        if not major_interval:
            self.axes.grid(False)
        else:
            self.axes.xaxis.set_major_locator(MultipleLocator(major_interval))
            self.axes.yaxis.set_major_locator(MultipleLocator(major_interval))
            
            self.axes.xaxis.set_minor_locator(AutoMinorLocator(5))
            self.axes.yaxis.set_minor_locator(AutoMinorLocator(5))

            self.axes.grid(which='major', linestyle=":", color="gray", alpha=0.3)
            self.axes.grid(which='minor', linestyle=":", color="gray", alpha=0.1)
    
    @property
    def axes(self):
        return self.view.canvas.ax
        
        
    def refresh(self, _=None):
        self.clear()
        self.plot_floorplan()
        self.mpl_items.refresh()
        #self.mpl_items_selector.refresh()
        self.toggle_delete()
        self.draw()

        
    def plot_floorplan(self):
        self.floorplan_image.set_data(self.model.floorplan.image)
        self.floorplan_image.set_extent(self.model.floorplan.extent)
        
        self.axes.set_xlim(self.model.dosemap.extent[:2])
        self.axes.set_ylim(self.model.dosemap.extent[2:])
        
        self.draw()
        
    
    def plot_dosemap(self, dosemap):
        if self._contour_lines is not None:
            for cline in self._contour_lines.collections:
                try:
                    cline.remove()
                except:
                    pass
                
        extent = self.model.dosemap.extent
        self.dosemap_image.set_data(dosemap)
        self.dosemap_image.set_extent(extent)
        
        clines = list(map(list, zip(*DOSEMAP_STYLE.ContourLines)))
        
        levels, colors, linestyles, linewidths = clines
        CS = self.axes.contour(dosemap, extent=extent, levels=levels, 
                                    colors=colors, linestyles=linestyles,
                                    linewidths=linewidths, origin="upper")
        
        h,_ = CS.legend_elements()
        
        leg = self.axes.legend(h, levels, handlelength=3, 
                                          title="Contours [mSv]", 
                                          framealpha=0.5)
        
        self.axes.add_artist(leg)
        self._contour_lines = CS
        self.draw()
       
        
        
    def style_dosemap(self):
        mpl_im = self.dosemap_image
        
        cmap = copy.copy(get_cmap(DOSEMAP_STYLE.ColorMapName))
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
        
        self.draw()
   
    def get_dosemap(self):        
        start = time.time()
        self.model.dosemap.extent = self.axes.get_xlim() + self.axes.get_ylim()
        dosemap = self.dosemapper.get_dosemap(self.model)   
        end = time.time()
        
        exec_time = round(end-start, 2)
        self.logger.info(f'Dosemap calculated in {exec_time}s')
        return dosemap
    
    def show_dosemap_pyshield(self):
        engine = self.model.dosemap.engine
        self.model.dosemap.engine = labels.PYSHIELD
        self.show_dosemap()
        self.model.dosemap.engine = engine
        
    def show_dosemap_radtracer(self):
        engine = self.model.dosemap.engine
        self.model.dosemap.engine = labels.RADTRACER
        self.show_dosemap()
        self.model.dosemap.engine = engine
        
    def show_dosemap(self):
        dosemap = self.get_dosemap()
        if dosemap is not None:
            self.plot_dosemap(dosemap)
            self.style_dosemap()
        else:
            self.refresh()
    
    @property
    def point_clicker(self):
        self.disable_point_clicker()
        self._point_clicker = PointClicker(self)
        return self._point_clicker
        
    def disable_point_clicker(self):
        if self._point_clicker is not None:
            self._point_clicker.disconnect(self)
        
    def add_model_item_by_mouse(self, label, multiple=False, 
                                position=None):
        
        
        if position is None:
            point_clicker = PointClicker(self)
        else:
            point_clicker = None
            
        def click(position):
            #check if right tool is still selected
            if self.view.toolbar.selected_tool == label:
                model_items = self.model.get_model_items_by_label(label)
                new_item = model_items.add_new_item(position=position)
                self.model.item_selector.select_item(new_item)
                if multiple:
                    self.add_model_item_by_mouse(label, multiple=multiple)
                else:
                    # deselect tool
                    self.view.toolbar.select_checkable_tool(toolname=None)
            else:
                if point_clicker is not None:
                    point_clicker.disconnect(self)
                
            
        if point_clicker is not None:
            
            point_clicker.connect(self, 
                                  self.point_clicker.EVENT_POINT_CLICKED, 
                                  click)     
        else:
            click(position)
                
    def add_wall_by_mouse(self, position=None, hold_button=False):
        
        if position is None:
            point_clicker = PointClicker(self)
        else:
            point_clicker = None
            
        def click(position):
            if point_clicker is not None:
                self.point_clicker.disconnect(self)
            
            #check if right tool is still selected            
            if self.view.toolbar.selected_tool == labels.WALLS:
                vertices = (position, position)
                
                # Find active shielding
                if isinstance(self.model.item_selector.selected_item, Wall):
                    shielding = self.model.item_selector.selected_item.shielding
                elif isinstance(self.model.item_selector.selected_item, Shielding):
                    shielding = self.model.item_selector.selected_item.name
                else:
                    shielding = labels.EMPTY_SHIELDING
                    
                    
                # Create new empyt wall
                new_item = self.model.walls.add_new_item(vertices=vertices,
                                                         shielding=shielding)
                # Move second vertex by mouse
                MovePointByMouse(mouse=self.mouse, model_item=new_item,
                                  vertex_index=1)
                
                self.draw()
                
        if position is None:
            point_clicker.connect(self, 
                                  self.point_clicker.EVENT_POINT_CLICKED, 
                                  click)     
        else:
            click(position)
        
        
        

    def toolbar_callback(self, event_data):
        toolname, checked = event_data
        
        if toolname == labels.PYSHIELD:
            self.show_dosemap_pyshield()
        elif toolname == labels.RADTRACER:
            self.show_dosemap_radtracer()
        
        elif toolname in (labels.SOURCES_CT, labels.SOURCES_NM, 
                          labels.SOURCES_XRAY, labels.CRITICAL_POINTS):
            
            self.add_model_item_by_mouse(toolname)
            
        elif toolname == labels.WALLS:
            self.add_wall_by_mouse()
        elif toolname == 'refresh':
            self.refresh()
        elif toolname == 'delete':
            if self.model.item_selector.selected_item is not None:
                self.model.remove_item(self.model.item_selector.selected_item)
