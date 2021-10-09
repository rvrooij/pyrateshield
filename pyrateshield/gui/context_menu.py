from PyQt5.QtWidgets import QMenu
from PyQt5.QtGui import QCursor
from pyrateshield import labels
from functools import partial
from copy import copy

from pyrateshield.model_items import Wall, ModelItem
from pyrateshield.gui.mpl_view import LineDrawer


class ContextMenuController:
    to_copy = None
    
    def __init__(self, model=None, view=None, mpl_controller=None,
                 controller=None):
        self.view = view
        self.model = model
        self.mpl_controller = mpl_controller
        
        self.mpl_controller.connect(self, mpl_controller.EVENT_PICK_RIGHT_CLICK,
                                    self.show_pick_context_menu)
        
        self.mpl_controller.mouse.connect(self, self.mpl_controller.mouse.RIGHT_CLICK_EVENT,
                                          self.show_canvas_context_menu)

    
    def show_canvas_context_menu(self, position=None):
        if self.mpl_controller.lock_mouse:
            return
        
        context_menu = QMenu(self.view)
       
        for label in [labels.SOURCES_CT, labels.SOURCES_XRAY,
                      labels.SOURCES_NM, labels.CRITICAL_POINTS]:
            
            title = 'Add ' + label + ' here'
            action = context_menu.addAction(title)
            callback = partial(self.add_item, label, position)
            
            action.triggered.connect(callback)
            
        action = context_menu.addAction('Start wall here')
        callback = partial(self.draw_wall, position)
        action.triggered.connect(callback)
        
            
        action = context_menu.addAction('Paste here')
        callback = partial(self.paste_item, position)
        action.triggered.connect(callback)
        
        
        if self.to_copy is None:
            action.setEnabled(False)
        
        context_menu.exec_(QCursor.pos())
            
    def add_item(self, label, position):
        if label == labels.SOURCES_CT:
            model_item = self.model.model.sources_ct.add_new_item(position=position)
        elif label == labels.SOURCES_NM:
            model_item = self.model.model.sources_nm.add_new_item(position=position)
        elif label == labels.SOURCES_XRAY:
            model_item =  self.model.model.sources_xray.add_new_item(position=position)
        elif label == labels.CRITICAL_POINTS:
            model_item =  self.model.model.critical_points.add_new_item(position=position)
            
        self.model.model.selected_item = model_item
        
        
        
    def show_pick_context_menu(self, event_data=None):
        item, position = event_data
        context_menu = QMenu(self.view)
        
        if isinstance(item, Wall):
            wall_draw_action = context_menu.addAction("Continue wall here")
            callback = partial(self.draw_wall, position)
            wall_draw_action.triggered.connect(callback)

        if isinstance(item, ModelItem):
            delete_action = context_menu.addAction("Delete")
            callback = lambda: self.model.model.delete_item(item)
            delete_action.triggered.connect(callback)
        
            copy_action = context_menu.addAction("Copy")
            callback = lambda: self.copy_item(item)
            copy_action.triggered.connect(callback)
        
        if not isinstance(item, Wall):
            # cutting / pasting a wall makes no sense
            cut_action = context_menu.addAction("Cut")
            callback = lambda: self.cut_item(item)
            cut_action.triggered.connect(callback)
            
            enabled_action = context_menu.addAction("Enabled")
            enabled_action.setCheckable(True)
            model_item = self.mpl_controller.mpl_items.get_model_item(item)
            enabled_action.setChecked(model_item.enabled)
            callback = lambda: self.set_enabled(model_item, enabled_action)
            enabled_action.triggered.connect(callback)
            
            

            
        context_menu.exec_(QCursor.pos())
        
    def set_enabled(self, model_item, qaction):
        model_item.enabled = qaction.isChecked()
        
        
    def draw_wall(self, position):
        vertices = (position, position)
        
        if isinstance(self.model.model.selected_item, Wall):
            shielding = self.model.model.selected_item.shielding
        else:
            shielding = self.model.model.shieldings[0].name
        
        wall = self.model.model.walls.add_new_item(shielding=shielding, 
                                                   vertices=vertices)
        
        self.model.model.walls.selected_item = wall
        
        line = self.mpl_controller.mpl_items.get_mpl_item(wall)
        
        drawer = LineDrawer(mpl_controller=self.mpl_controller, line=line,
                            wait_for_click=False)
        
        def draw_finished(vertices):
            wall.vertices = vertices
            self.model.model.walls.selected_item = wall
        
        drawer.connect(self, drawer.EVENT_DRAW_FINISHED, draw_finished)

    def copy_item(self, item):
        self.to_copy = copy(item)
        self.to_copy.disconnect()
        
    def paste_item(self, pos):
        self.to_copy.position = pos
        self.model.model.add_item(self.to_copy)
        self.model.model.selected_item = self.to_copy
        self.to_copy = None
        
    
    def cut_item(self, item):
        self.copy_item(item)
        self.model.model.delete_item(item)
        
    def delete_item(self, item):
        self.model.model.delete_item(item)