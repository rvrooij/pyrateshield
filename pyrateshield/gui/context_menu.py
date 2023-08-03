from PyQt5.QtWidgets import QMenu, QAction
from PyQt5.QtGui import QCursor
from PyQt5.QtCore import QPoint
from pyrateshield import labels
from pyrateshield.gui.graphics_items import GraphicsModelItem, PixelSizeLine, WallLine, Marker, GraphicsPoint
from functools import partial
import pyperclip
import yaml
from copy import copy, deepcopy
import numpy as np
from pyrateshield.model_items import Wall
#from pyrateshield.gui.mpl_items_controller import PixelSizeLine
import qtawesome as qta
SNAP_RADIUS_CM = 100



class ContextMenuController():
   
    
    def __init__(self, model=None, view=None, parent=None):
        
        self.parent = parent
        self.view = view
        self.set_model(model)
        
        self.view.rightMouseClick.connect(self.right_click)
        

    def set_model(self, model):
        self.model = model
   
    def right_click(self, event, pixel_item):
        self.event = event
        pos = self.view.mapToScene(event.pos())
        if not isinstance(pixel_item, GraphicsModelItem):
            
            self.show_canvas_context_menu(pos)
        else:
            self.show_pick_context_menu(pos, pixel_item)
            
    @property
    def copied_items(self):
        # get plain text from clipboard
        text = pyperclip.paste()
        
        try: 
            items = yaml.safe_load(text)
        except:
            print('Invalid yaml on clipboard!')
            return None
        
        if not isinstance(items, dict):
            print('No data dictionary could be loaded from clipboard')
            return None
        
        for key in items.keys():
            if key not in [labels.WALLS, labels.SOURCES_CT, 
                           labels.SOURCES_NM, labels.SOURCES_XRAY,
                           labels.CRITICAL_POINTS]:
                print(f'Invalid key found in dictionary: {key}')
                return None
        copied_items = {}
        for key, dict_items in items.items():
            if not isinstance(dict_items, list):
                print(f'{key} does not contain a list!')
                return None
            copied_items[key] = []            
            item_class = self.model.item_class_for_label(key)
            for dict_item in dict_items:
                try:
                    item = item_class.from_dict(dict_item)
                except:
                    print('Could not convert to {item_class.__class__.__name__}:\n {yaml.dump(dict_item)}')
                    return None
                
                if key == labels.SOURCES_NM:
                    if item.clearance not in self.model.clearances.itemNames():
                        print(f'Clearance {item.clearance} not defined!')
                elif key == labels.WALLS:
                    if item.shielding not in self.model.shieldings.itemNames():
                        print(f'Shielding {item.shielding} not definied!')
                
                copied_items[key] += [item]
        return copied_items
            
                
                
                        
            
                
    
        
    
    def show_canvas_context_menu(self, pos=None, _=None):
       
        
        context_menu = QMenu(self.view)
        pos_cm = self.model.floorplan.geometry.pixels_to_cm([pos.x(), pos.y()])
        
        toolbar = self.parent.toolbar_controller
        for label in [labels.SOURCES_CT, labels.SOURCES_XRAY,
                      labels.SOURCES_NM, labels.CRITICAL_POINTS, labels.WALLS]:
            
      
            title = 'Add ' + label + ' item'
            action = context_menu.addAction(title)
        
            interactive = label == labels.WALLS
            
            callback = partial(toolbar.new_model_item, pos_cm, label, 
                               interactive=interactive)
            
            action.triggered.connect(callback)
            
        
        
        copied_items = self.copied_items
    
        if copied_items is not None:
            ncopied_items = sum([len(items) for key, items in copied_items.items()\
                                 if key != labels.WALLS])
        else:
            ncopied_items = 0
        
        action = context_menu.addAction('Paste item(s) (keep position)')
        callback = self.paste
        action.triggered.connect(callback)
        action.setEnabled(ncopied_items > 0)
        
        action = context_menu.addAction('Paste item here')
        callback = lambda: self.paste(pos_cm=pos_cm)
        action.triggered.connect(callback)
        action.setEnabled(ncopied_items==1)
        
        
        
        menu_position = QPoint(round(pos.x()), round(pos.y()))
        menu_position = self.view.mapFromScene(menu_position)
        menu_position = self.view.mapToGlobal(menu_position)       
        context_menu.exec_(menu_position)
            
    def add_item(self, label, position):
        self.mpl_controller.view.toolbar.button_checked(label, True)
        self.mpl_controller.add_model_item(label, position)                
  
                    
    def get_snap_action(self, marker=None):
        pos = marker.pos()
        pos_cm = self.model.floorplan.geometry.pixels_to_cm([pos.x(), pos.y()])
        
        
        wall, index, _ = self.model.walls.get_closest_vertex(
            pos_cm, exclude_wall=marker.parent_line.model)
        
        
        closest_vertex = wall.vertices[index]
        
        
        # get_closest = self.model.walls.get_closest_vertex
        
        
        # wall, closest_vertex_index, distance = get_closest(position, 
        #                                                    exclude_wall=pixel_item.model)
        
        
        #if distance is not None and distance <= SNAP_RADIUS_CM:
                
        
        
        disp_vv = str([round(vi) for vi in closest_vertex])
    
        shielding = self.model.shieldings.itemByName(wall.shielding)
        
        action = "Snap to: " + shielding.name + ' at ' + disp_vv
        snap_action = QAction(action)
    
    
        if marker is marker.parent_line.marker1:
            vertex_index = 0
        elif marker is marker.parent_line.marker2:
            vertex_index = 1
            
        callback = partial(self.snap_wall, marker.parent_line, 
                           vertex_index, closest_vertex)
                                   
        snap_action.triggered.connect(callback)
    
        icon = qta.icon('fa5s.circle', color=shielding.color)
        snap_action.setIcon(icon)

        # else:
        #     snap_action = QAction('Snap to: ')
        #     snap_action.setEnabled(False)
        return snap_action
    
    def selection_to_dict(self):
        return [item.to_dict() for item in self.graphics.scene().selectedItems()]
    
    def paste(self, pos_cm=None):
        if self.copied_items is None:
            return
        
        for label, items in self.copied_items.items():
            sequence = self.model.get_attr_from_label(label)            
            for item in items:
                if pos_cm is not None:
                    item.position = pos_cm
                sequence.addItem(item)
                
        self.parent.graphics().scene().updateStyles()
            
            
        
    def centroid(self, items):
        points = []
        for item in items:
            if isinstance(item, Wall):
                points += [*item.vertices]
            else:
                points += [item.position]
            
        points = np.asarray(points)
        return np.mean(points, 0)
            
        
    
    def show_pick_context_menu(self, pos=None, pixel_item=None):
        pixel_item.setSelected(True)
        
        if isinstance(pixel_item, Marker) and not isinstance(pixel_item.parent_line, WallLine):
            return
        
        context_menu = QMenu(self.view)
      
       
        if not isinstance(pixel_item, GraphicsModelItem):
            print('not a pixelobject!')
            return
      
        
        if isinstance(pixel_item, GraphicsPoint):
         
            enabled_action = context_menu.addAction("Enabled")
            enabled_action.setCheckable(True)            
            enabled_action.setChecked(pixel_item.model.enabled)            
            enabled_action.triggered.connect(pixel_item.model.enable)
            
            cut_action = context_menu.addAction("Cut")
            callback = lambda: self.cut_item(pixel_item)
            cut_action.triggered.connect(callback)
                
        copy_action = context_menu.addAction("Copy")
        callback = self.copy_selected_items
        copy_action.triggered.connect(callback)
            
                    
        delete_action = context_menu.addAction("Delete")
        callback = partial(self.delete, pixel_item)
        delete_action.triggered.connect(callback)
                
        if isinstance(pixel_item, Marker):
     
            line = pixel_item.parent_line
            markers = [line.marker1, line.marker2]
            vertex_index = markers.index(pixel_item)
            wall_draw_action = context_menu.addAction("Continue wall here")
            
            callback = partial(self.continue_wall, line, vertex_index)
            
            
            wall_draw_action.triggered.connect(callback)
        
            snap_action = self.get_snap_action(marker=pixel_item)
                                                
                                               
            context_menu.addAction(snap_action)

            
        context_menu.exec_(QCursor.pos())
        
    def delete(self, pixel_item):
        if isinstance(pixel_item, WallLine):
            
            model_item = pixel_item.model
        elif isinstance(pixel_item, GraphicsPoint):
            model_item = pixel_item.model
            
        self.model.delete_item(model_item)
        

    def continue_wall(self, pixel_item, vertex_index):
        model_item = Wall.from_dict(pixel_item.model.to_dict())
        
        vertex = pixel_item.model.vertices[vertex_index]
        model_item.set_vertex(0, vertex)
        model_item.set_vertex(1, vertex)
        self.model.walls.addItem(model_item)
        pixel_item = self.parent.graphics().pixel_item_for_model_item(model_item)
        
        
        self.parent.toolbar_controller.item_to_move = pixel_item.model
        
        
        # pos = event.pos()
        # pos_cm = self.model.floorplan.geometry.pixels_to_cm([pos.x(), pos.y()])
        # pixel_item.set_vertex(vertex_index, pos_cm)
        
        
        
        # # 2 DO!
        
        # 
        # new_pixel_item = self.graphics.last_item_added
        
        # point_setter = [new_pixel_item.setP1, 
        #                 new_pixel_item.setP2][vertex_index]
        
        # self.graphics.mouse._point_setter = point_setter
        
    def snap_wall(self, wall, vertex_index, closest_vertex):     
        wall.model.set_vertex(vertex_index, closest_vertex)
       
    def copy_selected_items(self):
        selected = self.parent.graphics().scene().selectedGraphicsModelItems()
        
        selected_model_items = [item.model for item in selected]
        
        selected_model_items = self.model.sort_model_items(selected_model_items)
        
        # use deepcopy to prevent anchors and aliases in yaml
        to_yaml = {label: [deepcopy(item.to_dict()) for item in seq]\
                             for label, seq in selected_model_items.items()}
        
        # remove empty walls or sources
        to_yaml = {k: v for k, v in to_yaml.items() if len(v) > 0}
        
            
        self.copy_yaml = yaml.dump(to_yaml, default_flow_style=None)
        
        pyperclip.copy(self.copy_yaml)
        
        
        
        
        # if isinstance(item, WallLine):
        #     item = item.model
        # elif isinstance(item, GraphicsPoint):
        #     item = item.model
        # self.to_copy = (type(item), item.to_dict())
        
        # # copies yaml definition of object to clipboard :)
        # yaml_text = yaml.dump(self.to_copy[1], default_flow_style=None)
        # pyperclip.copy(yaml_text)
  
              
    def cut_item(self, pixel_item):
        self.copy_item(pixel_item)
        self.delete(pixel_item)
        
  