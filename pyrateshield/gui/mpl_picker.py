from pyrateshield import Logger, GLOBAL_LOG_LEVEL
from pyrateshield.gui.mpl_items_controller import MPLPoint, MPLWall
import numpy as np
#from matplotlib.backend_bases import MouseButton
LOG_LEVEL = GLOBAL_LOG_LEVEL
#LOG_LEVEL = 10


class MPLPicker(Logger):
    # Used by MPL to select objects by mouse, objects within radius are selected
    
    # 2DO dont use points but pixels
    PICKRADIUS_POINTS = 10
    
    def __init__(self, axes=None, mpl_items=None, item_selector=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        self.axes = axes
        self.mpl_items = mpl_items
        self.item_selector = item_selector
        self.enable_pick()
        
    def disable_pick(self):
        for item in self.mpl_items.plotted_items:
            item.disable_pick()
    
    def enable_pick(self):
        for item in self.mpl_items.plotted_items:
            item.enable_pick()
        
    @property
    def point_mpl_items(self):
        # return all enabled point items that are plotted by mpl_items
        return [item for item in self.mpl_items.plotted_items\
                if isinstance(item, MPLPoint) and item.get_pick_enabled()]
            
    @property
    def point_model_items(self):
        return [item.model_item for item in self.point_mpl_items]
    
            
    @property
    def wall_mpl_items(self):
        # return all walls that are plotted by mpl_items
        items = [item for item in self.mpl_items.plotted_items\
                 if isinstance(item, MPLWall) and item.get_pick_enabled()]
        if self.mpl_items.pixel_size.get_pick_enabled:
            items += [self.mpl_items.pixel_size]
        return items
            
    @property
    def wall_model_items(self):
        return [item.model_item for item in self.wall_mpl_items]
    
    @staticmethod
    def lineseg_dists(p, a, b):
        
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
    
    @property
    def pick_radius_cm(self):
        T =  self.axes.transData.inverted().transform
        pick_radius_cm = (T([self.PICKRADIUS_POINTS, 0]) - T([0, 0]))[0]
        return pick_radius_cm
    
    def pick_model_item(self, position):
        dpoint, point_item = self.pick_point_item(position)
        dwall, wall_item, vertex_index = self.pick_wall_item(position)
        
        if [point_item, wall_item].count(None) == 2:
            self.logger.debug('No wall or point picked')
            return None, None # nothing picked
        elif point_item is None:
            # wall picked
            return wall_item, vertex_index 
        elif wall_item is None:
            # point picked
            return point_item, None
        else:
            # wall and point could be picked return closest item
            index = (dpoint, dwall).index(min(dpoint, dwall))
            if index == 0:
                return point_item, None
            else:
                return wall_item, vertex_index
        
    def get_closest_wall_vertex(self, position, ignore_walls=None):
        if ignore_walls is None:
            ignore_walls = []
            
        wall_model_items = [item for item in self.wall_model_items\
                            if item not in ignore_walls]
        
        if len(wall_model_items) is None:
            return None, None
        
        vertex_index = None
        closest_wall = None
        min_distance = float('Inf')
        
        p = np.asarray(position)
        self.logger.debug(f'Position: {position}')
        for wall in wall_model_items:            
            for index, vertex in enumerate(wall.vertices):
                self.logger.debug(f'Vertex: {vertex}')
                vi = np.asarray(vertex)
                distance = np.linalg.norm(vi-p)
                if  distance < min_distance:
                    min_distance = distance
                    closest_wall = wall
                    vertex_index = index
        
        return closest_wall, vertex_index
        
        
        
    
    def pick_point_item(self, position):
        if len(self.point_mpl_items) == 0:
            self.logger.debug('No point items in view')
            return None, None
        
        positions = np.asarray([m.position for m in self.point_model_items], 
                               dtype=float)
        
        positions[:, 0] -= position[0]
        positions[:, 1] -= position[1]
        d = np.linalg.norm(positions, axis=1)
        
        # current selected model item by gui
        selected_item = self.item_selector.selected_item
        pick_radius_cm = self.pick_radius_cm
        
        if np.min(d) > pick_radius_cm:
            # No points within radius
            self.logger.debug(f'No point items within range {pick_radius_cm}')
            return None, None
    
        # first check if selected item is within radius
        if selected_item in self.point_model_items:
            self.logger.debug('Selected item is a point item')
            index = self.point_model_items.index(selected_item)
        else:
            self.logger.debug('Selected item is not a point item')
            index = None
            
        if index is None or d[index] > pick_radius_cm:
            # selected item not in picked radius, index closest item
            index = np.where(d==np.min(d))[0][0] 
            self.logger.debug(f'Item at {index} not currently selected')
            
        self.logger.debug(f'Picked item at distance {d[index]}')
            
        picked_model_item = self.point_model_items[index]
        if picked_model_item is selected_item:
            self.logger.debug('Will return current selected_item')
        
        return d[index], picked_model_item
    
         
    def pick_wall_item(self, position):                
        if len(self.wall_mpl_items) == 0:
            self.logger.debug('No walls in view')
            return None, None, None
        
        p = np.asarray(position, dtype=float)
        pick_radius_cm = self.pick_radius_cm
        

        # current selected model item by gui
        selected_item = self.item_selector.selected_item

        d = []
        for wall in self.wall_model_items:
            v = np.asarray(wall.vertices)
            d += [self.lineseg_dists(p[None, :], v[0, :], v[1, :])[0]]
        
        if np.min(d) > pick_radius_cm:
            self.logger.debug(f'No walls within range {pick_radius_cm}')
            return None, None, None
        
        # first check if selected item is within radius
        if selected_item in self.wall_model_items:
            index = self.wall_model_items.index(selected_item)
        else:
            index = None
                        
        if index is None or d[index] > pick_radius_cm:
            
            # selected item not in picked radius, index closest item
            index = np.where(d==np.min(d))[0][0] 
            self.logger.debug(f'Item at {index} not currently selected')
        
        mpl_wall = self.wall_mpl_items[index]
        
        # get the index of the selected vertex. Will be None if vertices
        # are too far away from distance
        vertex_index = mpl_wall.get_vertex_index_at_position(
            position, tolerance_cm=self.pick_radius_cm)
            
        picked_model_item = self.wall_model_items[index]     
        return d[index], picked_model_item, vertex_index
            
            
          