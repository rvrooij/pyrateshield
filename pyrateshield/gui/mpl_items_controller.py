from pyrateshield.model_items import MeasuredGeometry, Shielding, Wall, CriticalPoint, SourceNM, SourceCT, SourceXray, ModelItem
from collections.abc import MutableMapping, MutableSequence
from pyrateshield import labels
from pyrateshield.gui import styles
from pyrateshield import Logger
import numpy as np

LOG_LEVEL = Logger.LEVEL_DEBUG

class MplItemsPlotter(MutableSequence):
    _model = None
    def __init__(self, axes=None, model=None):
        MutableSequence.__init__(self)
        self.mpl_items = []
        self.model_items = []
        self.axes = axes
        self.model = model
       
    def __getitem__(self, index):
        return self.model_items[index]
        
    def __setitem__(self, index, value):
        self.model_items[index] = value
        self.mpl_items[index].remove()
        self.mpl_items[index] = self._new_item(value)   
 
    def __len__(self):
        return len(self.model_items)
    
    def insert(self, index, value):
        self.model_items.insert(index, value)
        self.mpl_items.insert(index, self._new_item(value))
        
        value.connect(self, value.EVENT_ENABLED_CHANGED,
                      self.set_enabled)
        
        self._draw()
        
    def set_enabled(self, item):
        mpl_item = self.get_mpl_item(item)
        model_item = self.get_model_item(item)
        
        style = styles.STYLES[model_item.label]
        
        if model_item.enabled:
            selected_style = style[styles.NORMAL]
        else:
            selected_style = style[styles.DISABLED]
            
        print(selected_style)
            
        mpl_item.update(selected_style)
        
        self._draw()
        
    def __delitem__(self, index):
        self.model_items[index].disconnect(self)
        del self.model_items[index]
        self.mpl_items[index].remove()
        del self.mpl_items[index]
        self._draw()
     
    def get_mpl_item(self, item):
        if item in self.model_items:
            return self.mpl_items[self.index(item)]
        elif item in self.mpl_items or item is None:
            return item
        else:
            raise IndexError(str(item))
        
    def get_model_item(self, item):
        if item in self.model_items or item is None:
            return item
        elif item in self.mpl_items:
            return self[self.mpl_items.index(item)]
        else:
            raise IndexError()
    
    def set_visible(self, visible):
        for mpl_item in self:
            mpl_item.set_visible(visible)
        
        for marker in self.line_markers:
            marker.set_visible(visible)
        
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        if self._model is not None:
            self._disconnect_model()
            
        self._model = model
        self.clear()
        
        containers = [self.model.sources_ct, self.model.sources_nm,
                      self.model.sources_xray, self.model.critical_points,
                      self.model.walls]
        
        for container in containers:
            for item in container:
                self.append(item)
        
        self._connect_model()

    def _disconnect_model(self):
        if self.model is None: return
        for obj in (self.model.sources_nm, self.model.sources_ct,
                    self.model.sources_xray, self.model.walls,
                    self.model.critical_points):
            obj.disconnect(self)
        

    def _connect_model(self):
        for obj in (self.model.sources_nm, self.model.sources_ct,
                    self.model.sources_xray, self.model.walls,
                    self.model.critical_points):
            
            obj.connect(self, obj.EVENT_ADD_ITEM,    self.append)
            obj.connect(self, obj.EVENT_REMOVE_ITEM, self.remove)
            obj.connect(self, obj.EVENT_UPDATE_ITEM, self._update_item)
            
        self.model.shieldings.connect(self, 
                                      self.model.shieldings.EVENT_UPDATE_ITEM,
                                      self._update_shielding)

    def _draw(self):
        self.axes.figure.canvas.draw_idle()
                
    def _new_item(self, model_item):
        
        if isinstance(model_item, Wall):
            mpl_item = self._plot_wall(model_item)
        elif isinstance(model_item, (SourceNM, SourceCT, 
                                     SourceXray, CriticalPoint)):
            mpl_item = self._plot_point(model_item)
        else:
            raise TypeError()
     
        self._draw() 
        
        return mpl_item
    
    def _plot_wall(self, model_item):
        shielding = self.model.get_shielding_by_name(model_item.shielding)
            
        fm = styles.STYLES[labels.WALLS][styles.DEFAULT]
        fm['color'] = shielding.color
        fm['linewidth'] = shielding.linewidth
           
        vertices_cm = np.array(model_item.vertices)

        
        mpl_item = self.axes.plot(vertices_cm[:, 0], vertices_cm[:, 1],
                                  picker=True, **fm)[0]
        
        return mpl_item
            
    def _plot_point(self, model_item):
        style = styles.STYLES[model_item.label]
        fm = {**style[styles.NORMAL], **style[styles.DEFAULT]}

        x, y = model_item.position

        mpl_item = self.axes.plot(x, y, picker=True, **fm)[0]
        
        return mpl_item

    def _update_item(self, model_item):
        if isinstance(model_item, Wall):
            # color of shielding, linewidth, line style and position can change dynamically
            self._update_wall(model_item)
        if isinstance(model_item, (SourceCT, SourceXray, SourceNM, CriticalPoint)):
            # just change position, nothing else will change
            mpl_item = self.get_mpl_item(model_item)
            mpl_item.set_data(model_item.position)
        elif isinstance(model_item, Shielding):
            self._update_shielding(model_item)
        self._draw()
        
    def _update_shielding(self, model_item):
        for index, item in enumerate(self):
            if isinstance(item, Wall):
                if item.shielding == model_item.name:
                    mpl_item = self.get_mpl_item(item)
                    mpl_item.set_color(model_item.color)
                    mpl_item.set_linewidth(model_item.linewidth)
        self._draw()
        
    def _update_wall(self, model_item):
        mpl_item = self.get_mpl_item(model_item)
        shielding = self.model.get_shielding_by_name(model_item.shielding)
            
        
        fm = styles.STYLES[labels.SHIELDING][styles.DEFAULT]
       
        fm['color'] = shielding.color
        fm['linewidth'] = shielding.linewidth
    
    
        fm['xdata'] = (model_item.vertices[0][0], model_item.vertices[1][0])
        fm['ydata'] = (model_item.vertices[0][1], model_item.vertices[1][1])
        
        mpl_item.update(fm)
        
            
        self._draw()
        

class MplItemsSelector(Logger):
    _selected_item = None
    
    def __init__(self, items=None, mouse=None):
        super().__init__(log_level=LOG_LEVEL)
        self.mouse = mouse
        self.items = items
        self.line_markers = []
        
    def _draw(self):
        self.items._draw()
        
    def clear(self):
        self.line_markers = []
        self._selected_item = None

        
    @property
    def selected_model_item(self):
        return self.items.get_model_item(self.selected_item)
    
    @property
    def selected_item(self):
        return self._selected_item
    
    @selected_item.setter
    def selected_item(self, item):
        self.set_selected_item(item)
        
    def set_selected_item(self, item):
        if item is not None:    
            item = self.items.get_mpl_item(item)
        
        if item is self.selected_item:
            return
        elif self.selected_item is not None:
            self._deselect_item(self.selected_item)
        
        if item is None: return
        
        model_item = self.items.get_model_item(item)
        
        self._select_item(item)
        self._selected_item = item
        
        
        
        
        if isinstance(model_item, Wall):
            model_item.connect(self, model_item.EVENT_UPDATE, 
                               self.move_line_markers)
        
        self._draw()
        
    def move_line_markers(self, model_item):
        mpl_item = self.items.get_mpl_item(model_item)
        if mpl_item is self.selected_item:
            for index, marker in enumerate(self.line_markers):
                marker.set_data(*model_item.vertices[index])
            self.items._draw() 
            
    
    def _select_point_item(self, mpl_item):
        model_item = self.items.get_model_item(mpl_item)
        self.logger.debug(f'Item selected {str(model_item)}')
        selected_style = styles.STYLES[model_item.label][styles.SELECTED]
        if len(selected_style) > 0:
            mpl_item.update(selected_style)

    def _deselect_item(self, mpl_item=None):
        if mpl_item is None:
            mpl_item = self.selected_item
            
        if mpl_item not in self.items.mpl_items:
            self._selected_item = None
            # possibly removed
            return
        
        if mpl_item is None: return
        
        model_item = self.items.get_model_item(mpl_item)
        
        if isinstance(model_item, Wall):
            self._deselect_line_item(mpl_item)
            model_item.disconnect(self)
        else:
            self._deselect_point_item(mpl_item)
            
        if mpl_item is self.selected_item:
            self._selected_item = None
            
  
        self._draw()
        

    def _deselect_point_item(self, mpl_item):
        model_item = self.items.get_model_item(mpl_item)
        
        self.logger.debug(f'Deselect {str(model_item)}')
        
        normal_style = styles.STYLES[model_item.label][styles.NORMAL]
        
        mpl_item.update(normal_style)


    def _select_item(self, mpl_item):
        model_item = self.items.get_model_item(mpl_item)
    
        if isinstance(model_item, Wall):
            self._select_line_item(mpl_item)
        else:
            if model_item.enabled:
                self._select_point_item(mpl_item)
        
        self._draw()
            
    def _deselect_line_item(self, mpl_item):
        if len(self.line_markers) == 0:
            return
        
        else:
            for marker in self.line_markers:
                marker.set_visible(False)
                
        mpl_item.set_picker(True)
        
    def _select_line_item(self, mpl_item):
        model_item = self.items.get_model_item(mpl_item)
        
        
        if len(self.line_markers) == 0:
            self.logger.debug('Drawing new wall markers!')
            self.line_markers = [self.items.axes.plot((0, 0), picker=True)[0], 
                                 self.items.axes.plot((0, 0), picker=True)[0]]
            
        selected_style = styles.STYLES[labels.WALLS][styles.SELECTED]
        
        # match shielding color
        shielding = self.items.model.get_shielding_by_name(model_item.shielding)
        selected_style['color'] = shielding.color
        
        
        mpl_item.set_picker(False)
        
        for index, marker in enumerate(self.line_markers):
            marker.set_visible(True)
            marker.update(selected_style)
            marker.set_data(*model_item.vertices[index])
            
    def select_line_marker(self, marker):
        self.logger.debug('Select wall marker')
        index = self.line_markers.index(marker)
        model_item = self.selected_model_item
        callback = lambda event: self.move_wall(model_item, index, event)
        self.mouse.connect(self, self.mouse.MOVE_EVENT, callback)
        self.mouse.connect(self, self.mouse.RELEASE_EVENT, self.mouse_release)
        
    def move_wall(self, model_item, index, position):
        self.logger.debug(f'Moving wall {index}, {position}')
        self.line_markers[index].set_xdata(position[0])
        self.line_markers[index].set_ydata(position[1])
        model_item.set_vertice(index, position)
        
    def mouse_release(self, event_data=None):
        self.logger.debug('Mouse Release')
        self.mouse.disconnect(self, self.mouse.MOVE_EVENT)
        self.mouse.disconnect(self, self.mouse.RELEASE_EVENT)

    def start_move_item(self, model_item):
        callback = lambda event: self.move_item(model_item, event)
        self.mouse.connect(self, self.mouse.MOVE_EVENT, callback)
        self.mouse.connect(self, self.mouse.RELEASE_EVENT, self.mouse_release)        
            
    def move_item(self, model_item, position):
        model_item.position = position
        

            

           
           
           
class MplOriginController():
    mpl_item = None
    _visible = None
    def __init__(self, model=None, axes=None):
        self.model = model
        self.axes = axes
        self.set_visible(False)
        
    def clear(self):
        self.mpl_item = None
        

        
    def _draw(self):
        self.axes.figure.canvas.draw_idle()
    
        
    def set_visible(self, visible=True):
        # origin always at 0, 0
        if self._visible != visible:
            self._visible = visible
            if self.mpl_item is None:
                fm = styles.STYLES[labels.ORIGIN_CM][styles.DEFAULT]
                self.mpl_item  = self.axes.plot(0, 0, **fm)[0]
            self.mpl_item.set_visible(visible)
            self._draw()
            
  
class MplPixelSizeController(MplOriginController):
    _mpl_item = None
    _visible = None
    def __init__(self, model=None, axes=None):
        super().__init__(model=model, axes=axes)
        
        self.model.connect(self, 
                           self.model.EVENT_UPDATE_GEOMETRY,
                           self.update)
        self.set_visible(False)
        
    @property
    def mpl_item(self):
        if self._mpl_item is None:
                fm = styles.STYLES[labels.PIXEL_SIZE_CM][styles.DEFAULT]
                self._mpl_item = self.axes.plot((0, 0), (0, 0), **fm)[0]
        return self._mpl_item
    
    @mpl_item.setter
    def mpl_item(self, item):
        self._mpl_item = item

        
    def update(self, event_data):
        if isinstance(self.model.geometry, MeasuredGeometry):
            self.mpl_item.set_data(self.model.geometry.vertices_cm)
        else:
            self.set_visible(False)
    
    def set_visible(self, visible):
        if self._visible != visible:
            self._visible = visible
            if not isinstance(self.model.geometry, MeasuredGeometry):
                if self.mpl_item is not None:
                    self.mpl_item.set_visible(False)
            else:
                self.mpl_item.set_data(self.model.geometry.vertices_cm)
                self.mpl_item.set_visible(visible)
                self._draw()

    
if __name__ == "__main__":
    import matplotlib.pyplot as plt
    from pyrateshield.model import Model
    axes = plt.axes()
    project = '/Users/marcel/git/pyrateshield/example_projects/SmallProject/project.psp'
    model = Model.load_from_project_file(project)
    
    items = MplItemsPlotter(model=model, axes=axes)
    
    
       
                
   
                       
   
            
            
   

    
    
    
       
            
    
    
            
        
        

        

