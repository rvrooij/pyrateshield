from PyQt5.QtWidgets import QMenu, QAction
from PyQt5.QtGui import QCursor
from PyQt5.QtCore import QPoint
from pyrateshield import labels
from pyrateshield.gui.graphics import PixelObject, PixelSizeLine, WallLine, Marker, GraphicsPoint
from functools import partial
import pyperclip
import yaml
from copy import copy

from pyrateshield.model_items import Wall
#from pyrateshield.gui.mpl_items_controller import PixelSizeLine
import qtawesome as qta
SNAP_RADIUS_CM = 100



class ContextMenuController():
    to_copy = None
    
    def __init__(self, model=None, graphics=None):
        
        
        self.graphics = graphics
        self.set_model(model)
        
        self.graphics.mouse.rightClicked.connect(self.right_click)
        

    def set_model(self, model):
        self.model = model
   
    def right_click(self, position, graphics_item, marker=None):
    
        if not isinstance(graphics_item, PixelObject):
            
            self.show_canvas_context_menu(position)
        else:
            pass
            
            self.show_pick_context_menu(position, graphics_item, marker)
    
    def show_canvas_context_menu(self, position=None):
       
        
        context_menu = QMenu(self.graphics.view)
        
        
       
        for label in [labels.SOURCES_CT, labels.SOURCES_XRAY,
                      labels.SOURCES_NM, labels.CRITICAL_POINTS]:
            
            title = 'Add ' + label + ' item'
            action = context_menu.addAction(title)
            callback = partial(self.graphics.new_point_model, position, label, False)
            
            action.triggered.connect(callback)
            
        action = context_menu.addAction('Start wall here')
        callback = partial(self.graphics.new_wall_model, position)
        action.triggered.connect(callback)
        
            
        action = context_menu.addAction('Paste item')
        # callback = partial(self.paste_item, position)
        # action.triggered.connect(callback)
        
        
        if self.to_copy is None or isinstance(self.to_copy, Wall):
            # pasting walls doesnt make sense
            action.setEnabled(False)
        
        
        menu_position = QPoint(round(position.x()), round(position.y()))
        menu_position = self.graphics.view.mapFromScene(menu_position)
        menu_position = self.graphics.view.mapToGlobal(menu_position)
        #menu_position = QPoint(round(position.x()), round(position.y()))
        context_menu.exec_(menu_position)
            
    def add_item(self, label, position):
        self.mpl_controller.view.toolbar.button_checked(label, True)
        self.mpl_controller.add_model_item(label, position)                
  
                    
    def get_snap_action(self, graphics_item, marker, position):
        
   
        
        get_closest = self.model.walls.get_closest_vertex
        
        closest_wall, distance = self.model.walls.get_closest_wall(position, exclude_wall=graphics_item.line_model)
        
        
        wall, closest_vertex_index, distance = get_closest(position, 
                                                           exclude_wall=graphics_item.line_model)
        
        
        if distance is not None and distance <= SNAP_RADIUS_CM:
                
            closest_vertex = wall.vertices[closest_vertex_index]
        
            disp_vv = str([round(vi) for vi in closest_vertex])
        
            shielding = self.model.shieldings.itemByName(wall.shielding)
            
            action = "Snap to: " + shielding.name + ' at ' + disp_vv
            snap_action = QAction(action)
        
        
            if marker is graphics_item.marker1:
                vertex_index = 0
            elif marker is graphics_item.marker2:
                vertex_index = 1
                
            callback = partial(self.snap_wall, graphics_item, 
                               vertex_index, closest_vertex)
                                       
            snap_action.triggered.connect(callback)
        
            icon = qta.icon('fa5s.circle', color=shielding.color)
            snap_action.setIcon(icon)

        else:
            snap_action = QAction('Snap to: ')
            snap_action.setEnabled(False)
        return snap_action
        
    def show_pick_context_menu(self, position, graphics_item, marker=None):
        context_menu = QMenu(self.graphics.view)
      
       
        if not isinstance(graphics_item, PixelObject):
            print('not a pixelobject!')
            return
        
        if isinstance(graphics_item, GraphicsPoint):
            print('Graphics Point')
            enabled_action = context_menu.addAction("Enabled")
            enabled_action.setCheckable(True)            
            enabled_action.setChecked(graphics_item.point_model.enabled)            
            enabled_action.triggered.connect(graphics_item.point_model.enable)
            
            cut_action = context_menu.addAction("Cut")
            callback = lambda: self.cut_item(graphics_item)
            cut_action.triggered.connect(callback)
                
        copy_action = context_menu.addAction("Copy")
        callback = lambda: self.copy_item(graphics_item)
        copy_action.triggered.connect(callback)
            
                    
        delete_action = context_menu.addAction("Delete")
        callback = partial(self.delete, graphics_item)
        delete_action.triggered.connect(callback)
                
        if marker is not None:
            print('Marker!')
            markers = [graphics_item.marker1, graphics_item.marker2]
            vertex_index = markers.index(marker)
            wall_draw_action = context_menu.addAction("Continue wall here")
            
            callback = partial(self.continue_wall, graphics_item, vertex_index)
            
            
            wall_draw_action.triggered.connect(callback)
            position_cm = graphics_item.pixel_point_to_cm(position)
            
            snap_action = self.get_snap_action(graphics_item, 
                                               marker, 
                                               position_cm)
                                               
            context_menu.addAction(snap_action)

            
        context_menu.exec_(QCursor.pos())
        
    def delete(self, graphics_item):
        if isinstance(graphics_item, WallLine):
            
            model_item = graphics_item.line_model
        elif isinstance(graphics_item, GraphicsPoint):
            model_item = graphics_item.point_model
            
        self.model.delete_item(model_item)
        

    def continue_wall(self, graphics_item, vertex_index):
        model_item = Wall.from_dict(graphics_item.line_model.to_dict())
        vertex = graphics_item.line_model.vertices[vertex_index]
        model_item.set_vertex(0, vertex)
        model_item.set_vertex(1, vertex)
        
        self.model.walls.addItem(model_item)
        new_graphics_item = self.graphics.last_item_added
        
        point_setter = [new_graphics_item.setP1, 
                        new_graphics_item.setP2][vertex_index]
        
        self.graphics.mouse._point_setter = point_setter
        
    def snap_wall(self, wall, vertex_index, closest_vertex):     
        wall.line_model.set_vertex(vertex_index, closest_vertex)
       
    def copy_item(self, item):
        if isinstance(item, WallLine):
            item = item.line_model
        elif isinstance(item, GraphicsPoint):
            item = item.point_model
        self.to_copy = (type(item), item.to_dict())
        
        # copies yaml definition of object to clipboard :)
        yaml_text = yaml.dump(self.to_copy[1], default_flow_style=None)
        pyperclip.copy(yaml_text)
        
    def paste_item(self, pos):
        item = self.to_copy[0].from_dict(self.to_copy[1])
        item.position = pos
        self.model.add_item(item)
              
    def cut_item(self, graphics_item):
        self.copy_item(graphics_item)
        self.delete(graphics_item)
        
  