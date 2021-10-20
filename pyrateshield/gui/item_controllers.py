from pyrateshield import labels
from pyrateshield.logger import Logger
from pyrateshield.gui.controllers import ModelUpdateController
from pyrateshield.gui.mpl_view import LineDrawer
from pyrateshield.model_items import Shielding

LOG_LEVEL = Logger.LEVEL_INFO

class EditModelItemControllerBase(Logger, ModelUpdateController):
    def __init__(self, model=None, view=None, mpl_controller=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        ModelUpdateController.__init__(self)
            
        
        self.view = view
        self.model = model
        self.mpl_controller = mpl_controller
        
        self.view.delete_button.clicked.connect(self.delete)
        

        self.view.connect(self, self.view.EVENT_VIEW_UPDATE,
                          self.write_to_model)
        
    def connect_model(self):
        super().connect_model()
           
        self.model_items.connect(self, 
                                 self.model_items.EVENT_UPDATE_ITEM,
                                 self.model_to_view)   
        
        self.model_items.connect(self, 
                                 self.model_items.EVENT_REMOVE_ITEM,
                                 self.remove_model_item)
        
        self.model_items.connect(self, 
                                 self.model_items.EVENT_ADD_ITEM,
                                 self.add_model_item)
        self.model.connect(self, 
                           self.model.EVENT_SELECT_ITEM,
                           self.model_to_view)
        
        if len(self.model_items) > 0:
            self.model_to_view(self.model_items[0])
        else:
            self.model_to_view(None)
            
    def add_model_item(self, _=None):
        if len(self.model_items) > 0:
            self.view.set_enabled(True)
    
    def remove_model_item(self, item=None):
        if len(self.model_items) > 0:
            self.model.selected_item = self.model_items[0]
        else:
            self.model_to_view(None)
                
        if len(self.model_items) == 0:
            self.view.set_enabled(False)
            self.view.clear()
            
    @property
    def model_items(self):
         return self.model.get_model_items_by_label(self.ITEM_LABEL)
     
    def get_item_in_view(self):
         pass
     
    def write_to_model(self, _=None):
        item = self.get_item_in_view()
        if item is not None:
            print(type(self.model.selected_item))
            item.update_by_dict(self.view.to_dict())
            print(type(self.model.selected_item))
    
             
    def delete(self):
        item = self.get_item_in_view()

        if item is not None:
            index = self.model_items.index(item)
            del self.model_items[index]
            if item == self.model.selected_item:
                self.model.selected_item = None
     
    def model_to_view(self, item=None):
        self.view.disable_connection(self)
        if item not in self.model_items:
            print('Item not in model_items!!!')
            return
        
        if item is None:
            self.view.clear()
        else:
            self.view.from_dict(item.to_dict())
        self.view.enable_connection(self)
        return item
    
    def new(self, **kwargs):
        #2DO deselect toolbar
        new_item = self.model_items.add_new_item(**kwargs)
        self.model.selected_item = new_item
        
    def refresh(self):
        item = self.get_item_in_view()
        self.model_to_view(item)
        if len(self.model_items) == 0:
            self.view.clear()
            self.view.setEnabled(False)
        else:
            self.view.setEnabled(True)

class EditNamedModelItemController(EditModelItemControllerBase):  
    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view, mpl_controller=mpl_controller)
        
        self.view.connect(self, self.view.EVENT_LIST_SELECTION, 
                          self.list_selection_callback)
        
        self.view.new_button.clicked.connect(self.new)
        
    def connect_model(self):
        super().connect_model()
        self.model_items.connect(self, self.model_items.EVENT_NAME_UPDATE,
                                 self.model_has_new_name)
        
        self.update_list()
        
    def update_list(self):
        self.view.list_items = self.item_names
        
        
    def add_model_item(self, _=None):
        super().add_model_item()
        self.update_list()
        
    def remove_model_item(self, _=None):
        super().remove_model_item()
        self.update_list()
        
    def get_item_in_view(self):
        if len(self.model_items) == 0:
            return None
        else:
            name = self.view.list.currentText()
            item = self.get_item_by_name(name)
        return item
    
    @property
    def item_names(self):
        return [item.name for item in self.model_items] 
    
    
    def get_item_by_name(self, name):
        if name not in self.item_names:
            return None
        
        index = self.item_names.index(name) 
    
        return self.model_items[index]
    
    def model_has_new_name(self, item=None):
        self.update_list()
        if item == self.get_item_in_view():
            print(item)
            self.model_to_view(item)
            
    
    def list_selection_callback(self, index=None):
        print('AAA LIST SELECTION')
        # print('list callback!')
        # item = self.get_item_in_view()
        self.model.selected_item = self.model_items[index]

class EditPositionNamedModelItemController(EditNamedModelItemController):
    def new(self, _=None):
        xrange = self.mpl_controller.axes.get_xlim()
        yrange = self.mpl_controller.axes.get_ylim()
        
        position = ((xrange[0] + xrange[1])/2, (yrange[0] + yrange[1]) /2)
        
        super().new(position=position)

class EditSourceCTController(EditPositionNamedModelItemController):
    ITEM_LABEL = labels.SOURCES_CT
    
class EditSourceXrayController(EditPositionNamedModelItemController):
    ITEM_LABEL = labels.SOURCES_XRAY

class EditCriticalPointsController(EditPositionNamedModelItemController):
    ITEM_LABEL = labels.CRITICAL_POINTS
    
class EditSourcesNMController(EditPositionNamedModelItemController):
    ITEM_LABEL = labels.SOURCES_NM

class EditShieldingController(EditNamedModelItemController):
    ITEM_LABEL = labels.SHIELDINGS
      
    @property
    def used_shieldings(self):
        shieldings = [labels.EMPTY_SHIELDING]
        if self.model.walls is not None:
            shieldings += [wall.shielding for wall in self.model.walls]
        return list(set(shieldings))

    
    def model_to_view(self, item=None):
        
        super().model_to_view(item)
        
        if item in self.model_items:
            self.set_delete_button_status()
            
        elif item in self.model.walls:
            shielding = self.get_item_by_name(item.shielding)
            self.model_to_view(shielding)
    
    def refresh(self):
        super().refresh()
        self.set_delete_button_status()
        
    def set_delete_button_status(self):
        item = self.get_item_in_view()
        if item is None: 
            return
        else:
            if item.name in self.used_shieldings: 
                self.view.delete_button.setEnabled(False)
            else:
                self.view.delete_button.setEnabled(True)
            
            
    def write_to_model(self, _=None):
        if self.model.selected_item in self.model_items:
            old_name = self.model.selected_item.name
        else:
            old_name = None

        super().write_to_model()
        
        new_name = self.model.selected_item.name
        
        self.update_wall_shielding_names(old_name, new_name)
        


    def update_wall_shielding_names(self, old_name, new_name):
        if old_name is None or old_name == new_name:
            return
        print(f'Updating shielding names from {old_name} to {new_name}')
        event_name = self.model.walls.EVENT_UPDATE_ITEM
        
        # dont trigger update for change of name
        self.model.walls.disable_connection(event_name=event_name)
        for wall in self.model.walls:
            if wall.shielding == old_name:
                wall.shielding = new_name
        self.model.walls.enable_connection(event_name=event_name)
        
        
class EditWallsController(EditModelItemControllerBase):
    ITEM_LABEL = labels.WALLS
    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view, mpl_controller=mpl_controller)

       
        
        self.view.draw_new_button.clicked.connect(lambda _: self.draw())
        

        self.view.connect(self, self.view.EVENT_SCROLL, self.update_by_scroll)
        self.update_shieldings()
        
    def get_item_in_view(self):
        if len(self.model_items) == 0:
            return None
        else:
            index = self.view.scroll_widget.value()
            return self.model_items[index]
        

    def connect_model(self):
        super().connect_model()
        
        self.model.shieldings.connect(self, 
                                      self.model.shieldings.EVENT_ADD_ITEM,
                                      self.update_shieldings)
        
        self.model.shieldings.connect(self, 
                                      self.model.shieldings.EVENT_REMOVE_ITEM,
                                      self.update_shieldings)
        
        self.model.shieldings.connect(self,
                                      self.model.shieldings.EVENT_NAME_UPDATE,
                                      self.update_shieldings)
        
        self.update_scroll_length()
        
    def update_by_scroll(self, index):
        print('update_by_scroll')
        self.model.selected_item = self.model_items[index]
        
    def add_model_item(self, _=None):
        super().add_model_item()
        self.update_scroll_length()
        
    
    def remove_model_item(self, _=None):
        super().remove_model_item()
        self.update_scroll_length()
        
        if len(self.model_items) == 0:
            self.view.set_enabled(False)
        
    def update_scroll_length(self):
        print('update scroll length')
        self.view.scroll_widget.setMaximum(max(0, len(self.model_items)-1))
        
        if self.model.selected_item is not None:
            index = self.model_items.index(self.model.selected_item)
            self.view.scroll_widget.setValue(index)
        
    
    def model_to_view(self, model=None):
        if model not in self.model_items:
            return

        super().model_to_view(model)
        self.view.disable_connection(self)
        index = self.model_items.index(model)
        self.view.set_index(index) 
        self.view.enable_connection(self)
            

    def update_shieldings(self, event_data=None):
        print('Update shieldings1!')
        self.view.disable_connection(self, self.view.EVENT_VIEW_UPDATE)
        
        shieldings = [item.name for item in self.model.shieldings]
        
        self.view.shielding_list.clear()
        self.view.shielding_list.addItems(shieldings)
        print('Update shieldings2!')
        
        if self.get_item_in_view() is not None:
            self.view.set_combo_to_text(self.view.shielding_list,
                                        self.get_item_in_view().shielding)
        else:
            self.view.set_combo_to_text(self.view.shielding_list,
                                        labels.EMPTY_SHIELDING)
            
        print('Update shieldings3!')
            
        print(self.model.selected_item)
        self.view.enable_connection(self, self.view.EVENT_VIEW_UPDATE)
           
    def draw(self, event_data=None):
        # deselect zoom pan if selected
        self.mpl_controller.view.toolbar.deselect()
        
        item = self.model_items.add_new_item()
        
        
        # takes few ms for mpl to plot and be able to return line item

        line = self.mpl_controller.mpl_items.get_mpl_item(item)

        self.drawer = LineDrawer(mpl_controller=self.mpl_controller,
                                 line=line)
                            
        
        def draw_finished(vertices):
        
            item.vertices = vertices
            
            self.model_items.selected_item = item

        self.drawer.connect(self, self.drawer.EVENT_DRAW_FINISHED, 
                            draw_finished)
        
   
    @property
    def shielding(self):
        if self.model_items.selected_item is None or len(self.model.shieldings) == 0:
           return Shielding()
        else:
            return [item for item in self.model.shieldings\
                    if item.name == self.model_items.selected_item.shielding][0]
                
        
        