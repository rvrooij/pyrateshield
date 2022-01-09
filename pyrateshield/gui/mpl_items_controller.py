import numpy as np
from pyrateshield.model_items import Wall
from pyrateshield.floorplan_and_dosemap import MeasuredGeometry
                                     
from pyrateshield import labels
from pyrateshield.gui import styles
from pyrateshield import Logger, GLOBAL_LOG_LEVEL

LOG_LEVEL = GLOBAL_LOG_LEVEL


class MplItemsPlotter(Logger):
    _model = None
    
    def __init__(self, axes=None, model=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        self.plotted_items = []
        self.axes = axes
        self.model = model
        
    @property
    def model_items(self):
        return [*self.model.sources_ct, 
                *self.model.sources_nm,
                *self.model.sources_xray, 
                *self.model.critical_points,
                *self.model.walls]
    
    def set_callbacks(self):
        for container in [self.model.sources_ct, 
                          self.model.sources_nm,
                          self.model.sources_xray, 
                          self.model.critical_points,
                          self.model.walls]:
            
            container.connect(self, container.EVENT_ADD_ITEM,
                              self.add_mpl_item)
            
            container.connect(self, container.EVENT_WILL_REMOVE_ITEM,
                              self.remove_model_item)
            
        self.model.item_selector.connect(self, self.model.item_selector.EVENT_SELECT_ITEM, self.select)
    
    def find_item_by_matplotlib(self, matplotlib_item):
        mpl_item = None
        for item in self.plotted_items:
            if item.contains_matplotlib_item(matplotlib_item):
                mpl_item = item
        return mpl_item
    
    def mpl_item(self, model_item):
        mpl_item = None
        for item in self.plotted_items:
            if item.model_item is model_item:
                mpl_item = item                
        return mpl_item
    
               
        
    def disconnect(self):
        if self.model is None: return
        
        for container in (self.model.sources_nm, 
                          self.model.sources_ct,
                          self.model.sources_xray, 
                          self.model.walls,
                          self.model.critical_points,
                          self.model.item_selector):
            container.disconnect(self)
        
    def select(self, model_item):
        self.logger.debug(f'Will Select Model Item of type {type(model_item)}!')
        
        
        for mpl_item in self.plotted_items:
            if mpl_item.model_item is not model_item:
                mpl_item.deselect()
            else:
                self.logger.debug('Item Selected!')
                mpl_item.select()
        
    
    def clear(self):
        for item in self.plotted_items:
            item.remove()
        self.plotted_items = []
        
    def refresh(self):
        self.clear()
        for model_item in self.model_items:
            self.add_mpl_item(model_item)
        
    def remove_model_item(self, model_item):
        for mpl_item in self.plotted_items:
            if mpl_item.model_item is model_item:
                mpl_item.remove()
                self.plotted_items.remove(mpl_item)
                
    
    def add_mpl_item(self, model_item):
        if isinstance(model_item, Wall):
            mpl_item = MPLWall(model_item=model_item, 
                               shieldings=self.model.shieldings,
                               axes=self.axes)
        else:
            mpl_item = MPLPoint(model_item=model_item, axes=self.axes)
        
        if model_item == self.model.item_selector.select_item:
            mpl_item.select()
        
        self.plotted_items += [mpl_item]
        
    
                         
            
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        if model is self.model:
            return
        if self._model is not None:
            self.disconnect()
            
        self._model = model
        self.set_callbacks()
        self.refresh()
        
    
class MPLPoint(Logger):
    selected = False
    enabled = False
    
    def __init__(self, model_item=None, axes=None):
        Logger.__init__(self)
        self.axes = axes
        self.model_item = model_item
        self.plot()
        
        self.model_item.connect(self, self.model_item.EVENT_UPDATE,
                                self.update)
        
    
    def remove(self):
        self.model_item.disconnect(self)
        self.mpl_item.remove()
        self.draw()
    
    def plot(self):
        if self.model_item.enabled:
            style = styles.STYLES[self.model_item.label][styles.DEFAULT]
            self.enabled = True
        else:
            style = styles.STYLES[self.model_item.label][styles.DISABLED]
            self.enabled = False
        
        X, Y = self.model_item.position
        
        self.mpl_item = self.axes.plot(X, Y, **style)[0]
        self.draw()
        
    def update(self, event_data):
        model_item, label, old_value, value = event_data
        
        if label == labels.POSITION:
            self.mpl_item.set_xdata(value[0])
            self.mpl_item.set_ydata(value[1])
            
        if label == labels.ENABLED:
            if value:
                self.enable()
            else:
                self.disable()
        self.draw()
                
    def select(self):
        if self.selected:
            return
        
        style = styles.STYLES[self.model_item.label][styles.SELECTED]
        self.mpl_item.update(style)
        self.selected = True
        self.logger.debug(f'Selected Point Item: {self.model_item.name}')
        self.draw()
        
    def deselect(self):
        if not self.selected:
            return
        
        if self.model_item.enabled:
            style = styles.STYLES[self.model_item.label][styles.DEFAULT]
            self.mpl_item.update(style)
        else:
            style = styles.STYLES[self.model_item.label][styles.DISABLED]
            self.mpl_item.update(style)
        self.enabled = self.model_item.enabled
        self.selected = False
        self.draw()
                
    def enable(self):
        if self.enabled:
            return
        
        style = styles.STYLES[self.model_item.label][styles.DEFAULT]
        self.mpl_item.update(style)
        self.enabled = True
        self.draw()
        
    def disable(self):
        if not self.enabled:
            return
        style = styles.STYLES[self.model_item.label][styles.DISABLED]
        self.mpl_item.update(style)
        self.enabled = False
        self.draw()
    
    def contains_matplotlib_item(self, mpl_item):
        return mpl_item == self.mpl_item
        
    
    def draw(self):
        self.axes.figure.canvas.draw_idle()    

class MPLWall(Logger):
    selected = False
    def __init__(self, model_item=None, shieldings=None, axes=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        self.axes = axes
        self.shieldings = shieldings
        self.model_item = model_item
        self.plot()
        self.model_item.connect(self, self.model_item.EVENT_UPDATE,
                                self.update)
    def remove(self):
        self.model_item.disconnect(self)
        self.mpl_item.remove()
        self.draw()
        
    def plot(self):
        
        # Plot Line on Axes
        shielding = self.shieldings.get_shielding_by_name(self.model_item.shielding)
        style = styles.STYLES[labels.WALLS][styles.DEFAULT].copy()
        style['color'] = shielding.color
        style['linewidth'] = shielding.linewidth
        X = (self.model_item.vertices[0][0], self.model_item.vertices[1][0])
        Y = (self.model_item.vertices[0][1], self.model_item.vertices[1][1])   
        
        self.mpl_item = self.axes.plot(X, Y, **style)[0]
        
        
        # Plot Selection Markers, only visible when item is selected
        style = styles.STYLES[labels.WALL_MARKER][styles.DEFAULT].copy()
        style['color'] = shielding.color
        marker1 = self.axes.plot(X[0], Y[0], **style)[0]
        marker2 = self.axes.plot(X[1], Y[1], **style)[0]
        self.markers = (marker1, marker2)
        self.draw()
                                            
    def update(self, event_data):
        self.logger.debug(f'Update Wall with event data: {str(event_data)}')
        model_item, label, old_value, value = event_data
        
        if label == labels.VERTICES:
            self.mpl_item.set_xdata((value[0][0], value[1][0]))
            self.mpl_item.set_ydata((value[0][1], value[1][1]))
            
            self.markers[0].set_xdata(value[0][0],)
            self.markers[0].set_ydata(value[0][1],)
            
            self.markers[1].set_xdata(value[1][0],)
            self.markers[1].set_ydata(value[1][1],)
    
            self.draw()
            
        elif label == labels.SHIELDING or label == labels.COLOR or label==labels.LINEWIDTH:
            self.logger.debug('Updating shielding of wall')
            shielding = self.shieldings.get_shielding_by_name(self.model_item.shielding)
            self.logger.debug(f'Name of shielding {shielding.name}')
            fm = {'color': shielding.color, 'linewidth': shielding.linewidth}
            self.mpl_item.update(fm)
        
            if label == labels.SHIELDING or label == labels.COLOR:
                self.markers[0].update({'color': shielding.color})
                self.markers[1].update({'color': shielding.color})
            self.draw()

    def select(self):
        self.logger.debug('MPLWall Item Selected!')
        
        # if self.selected:
        #     return
        
        style = styles.STYLES[labels.WALLS][styles.SELECTED]
        self.mpl_item.update(style)
         
        style = styles.STYLES[labels.WALL_MARKER][styles.SELECTED]
        self.markers[0].update(style)
        self.markers[1].update(style)
        self.selected = True
        
        
        self.draw()
        
    def deselect(self):
        if not self.selected:
            return
        self.logger.debug('MPLWall Item Selected!')
        style = styles.STYLES[labels.WALLS][styles.DEFAULT]
        self.mpl_item.update(style)
        
        style = styles.STYLES[labels.WALL_MARKER][styles.DEFAULT]
        self.markers[0].update(style)
        self.markers[1].update(style)
        self.selected=False
        self.draw()
        
        
    def contains_matplotlib_item(self, mpl_item):
        return mpl_item is self.mpl_item or mpl_item in self.markers
        
    def draw(self):
        self.axes.figure.canvas.draw_idle()
        
    
    def get_vertex_index_at_position(self, position, tolerance_cm=0):
        # needed by gui
        if tolerance_cm == 0:
            if position not in self.vertices:
                return None
            else:
                return self.vertices.index(position)
        else:
            # check if position is close enough to vertices
            v1, v2 = self.model_item.vertices
            d1 = np.linalg.norm(np.asarray(v1) - np.asarray(position))
            d2 = np.linalg.norm(np.asarray(v2) - np.asarray(position))
            
            if d1 > tolerance_cm and d2 > tolerance_cm:
                # vertices to far away from position
                return None
            else:
                # return vertex index with closest distance
                return [d1, d2].index(min([d1, d2]))
            
   

class MplOriginController():
    _mpl_item = None
    def __init__(self, model=None, axes=None):
        self.model = model
        self.axes = axes
       
        # self.model.connect(self, 
        #                    self.model.EVENT_UPDATE_GEOMETRY,
        #                    self.update)
        
    @property
    def mpl_item(self):
        if self._mpl_item is None:
            self._mpl_item = self._get_mpl_item()
        return self._mpl_item
    
    def _get_mpl_item(self):
        fm = styles.STYLES[labels.ORIGIN_CM][styles.DEFAULT]
        mpl_item  = self.axes.plot(0, 0, **fm)[0]
        return mpl_item
    
    def update(self, event_data=None, mpl_item=None):
        if mpl_item is None:
            mpl_item = self.mpl_item
        mpl_item.set_data((0, 0))
        
    def clear(self):
        self._mpl_item = None
        
    def get_visible(self):
        return self.mpl_item.get_visible()
        
    def _draw(self):
        self.axes.figure.canvas.draw_idle()
    
        
    def set_visible(self, visible=True):
        # origin always at 0, 0
        if visible != self.get_visible(): 
            self.mpl_item.set_visible(visible)
            self._draw()
            
  
class MplPixelSizeController(MplOriginController):
    def __init__(self, model=None, axes=None):
        super().__init__(model=model, axes=axes)
        self.update()
        
    def _get_mpl_item(self):
        fm = styles.STYLES[labels.PIXEL_SIZE_CM][styles.DEFAULT]
 
        mpl_item = self.axes.plot((0, 0), (0, 0), **fm)[0]
        self.update(mpl_item=mpl_item)
        return mpl_item
    
    def update(self, event_data=None, mpl_item=None):
        if mpl_item is None:
            mpl_item = self.mpl_item
        if isinstance(self.model.geometry, MeasuredGeometry):
            vv = self.model.geometry.vertices_cm

            mpl_item.set_xdata([vv[0][0], vv[1][0]])
            mpl_item.set_ydata([vv[0][1], vv[1][1]])
            self._draw()
        else:
            mpl_item.set_visible(False)
    



    
if __name__ == "__main__":
    import matplotlib.pyplot as plt
    from pyrateshield.model import Model
    axes = plt.axes()
    project = '/Users/marcel/git/pyrateshield/example_projects/SmallProject/project.psp'
    model = Model.load_from_project_file(project)
    
    items = MplItemsPlotter(model=model, axes=axes)
    
    
       
                
   
                       
   
            
            
   

    
    
    
       
            
    
    
            
        
        

        

