from pyrateshield import labels
from pyrateshield.logger import Logger, GLOBAL_LOG_LEVEL
from pyrateshield.gui.item_views import safe_set_value_to_widget
from pyrateshield.gui.controllers import ModelUpdateController

import qtawesome as qta
LOG_LEVEL = GLOBAL_LOG_LEVEL
LOG_LEVEL = 10

class EditModelItemControllerBase(Logger, ModelUpdateController):
    def __init__(self, model=None, view=None, mpl_controller=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        ModelUpdateController.__init__(self)
        
        if mpl_controller is None:
            raise
        
        self.view = view
        self.model = model
        self.mpl_controller = mpl_controller

        self.view.connect(self, self.view.EVENT_VIEW_UPDATE,
                          self.write_to_model)
        
        if len(self.model_items) > 0:
            self.model_to_view(self.model_items[0])
        
    def connect_model(self):
        super().connect_model()
           
        self.model_items.connect(self, 
                                 self.model_items.EVENT_UPDATE_ITEM,
                                 self.model_update_callback)   
        
        self.model_items.connect(self, 
                                  self.model_items.EVENT_REMOVE_ITEM,
                                  self.item_removed)
        
        self.model_items.connect(self, 
                                  self.model_items.EVENT_ADD_ITEM,
                                  self.item_added)
        
        self.model.item_selector.connect(self, 
                                         self.model.item_selector.EVENT_SELECT_ITEM,
                                         self.select_item_callback)
        
        if len(self.model_items) > 0:
            self.model_to_view(self.model_items[0])
        
    def item_added(self, item=None):
        self.model_to_view(item)
        
    def item_removed(self, item=None):
         if self.model.item_selector.selected_item in self.model_items:
             self.model_to_view(self.model.item_selector.selected_item)
         elif len(self.model_items) > 0:
             self.model_to_view(self.model_items[0])
         else:
             self.view.clear()

    
    def select_item_callback(self, item):
        self.logger.debug('Select Item Callback')
        if item in self.model_items:
            self.model_to_view(item)
            
    @property
    def model_items(self):
         return self.model.get_model_items_by_label(self.ITEM_LABEL)
     
     
    def write_to_model(self, event_data=None):
        item = self.get_item_in_view()
        if item is not None:
            item.update_by_dict(event_data)

            
            
    def model_to_view(self, item):
        self.view.disable_connection(self)
        self.logger.debug('Model to View')
        if item not in self.model_items:
            return
        
        if item is None:
            self.view.clear()
        else:
            self.logger.debug(f'Setting item of type {type(item)} to view')
            self.logger.debug(f'{str(item.to_dict())}')
            self.view.from_dict(item.to_dict())
        
        self.view.enable_connection(self)
        
    
    
    def new(self, **kwargs):
        self.mpl_controller.view.toolbar.deselect()
        self.model_items.add_new_item(**kwargs)
        
        
    def model_update_callback(self, event_data=None):
        self.logger.debug('model_update_callback event_data {str(event_data)}')
        #self.view.disable_connection(self)
        item, label, old_value, value = event_data
        
        if item is not self.model.item_selector.selected_item:
            return

        
        self.view.from_dict({label: value})
        
        
        
        self.logger.debug('model_update_callback finished')
        

class EditNamedModelItemController(EditModelItemControllerBase):  
    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view, mpl_controller=mpl_controller)
        
        self.update_list()
        
        if len(self.model_items) > 0:
            self.model_to_view(self.model_items[0])
            
        self.view.connect(self, self.view.EVENT_LIST_SELECTION, 
                          self.list_selection_callback)
    
    def model_update_callback(self, event_data=None):
        item, label, old_value, value = event_data
        if label == labels.NAME:
            self.update_list()
        
        super().model_update_callback(event_data=event_data)
        

    
        
    def connect_model(self):
        super().connect_model()
        self.update_list()
    
   
    
    def item_added(self, item=None):
        self.update_list()
        super().item_added(item=item)
       
        
    def item_removed(self, item=None):
        self.update_list()
        super().item_removed(item=item)
        
   
        
    def update_list(self):
        self.view.disable_connection(self)
        current_index = self.view.list.currentIndex()
        self.view.list.clear()
        
        
        
        for item in self.model_items:
            self.add_list_item(item)
        
        if self.view.list.count() >= current_index:
            self.view.list.setCurrentIndex(current_index)
        
        self.logger.debug(f'New selected list item: {self.view.list.currentText()}')
        self.view.enable_connection(self)
        
    def add_list_item(self, model_item):
        self.view.list.addItem(model_item.name)
        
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
            
    def model_to_view(self, item=None):
        self.view.disable_connection(self)
        if item not in self.model_items:
            return
        #self.view.disable_connection(self)
        self.view.list.setCurrentIndex(self.model_items.index(item))
        super().model_to_view(item)
        self.view.enable_connection(self)
        
    # def refresh(self, _=None):
    #     #self.view.disable_connection(self)
    #     self.logger.debug('Updating list..')
    #     self.update_list()
    #     self.logger.debug('Update list finished....')
    #     super().refresh()
        
        
        
    def list_selection_callback(self, index=None):
        self.model.item_selector.select_item(self.model_items[index])
        #self.model_to_view(self.model_items[index])
        
    @property
    def list_items(self):
        return [self.view.list.itemText(i)\
                for i in range(self.view.list.count())]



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
    
    def connect_model(self):
        super().connect_model()
        
        self.model.biological_clearance.connect(self, 
                                                self.model.shieldings.EVENT_UPDATE_ITEM,
                                                self.update_biological_clearance)
        
    def update_biological_clearance(self, event_data=None):
        model_item, label, old_value, value = event_data
        if label == labels.NAME:
            self.update_biological_clearance_list()
    
        
    def update_biological_clearance_list(self, event_data=None):
        item = self.get_item_in_view()
        
        if item is None:
            current_clearance = None
        else:
            current_clearance = item.biological_clearance
        
        self.view.biological_clearance_list.clear()
        
        for item in self.model.biological_clearance:
            self.view.biological_clearance_list.addItem(item.name)

        if current_clearance is not None:
            safe_set_value_to_widget(self.view.biological_clearance_list, current_clearance)
            
            
        
    
class EditBiologicalClearanceModel(EditNamedModelItemController):
    ITEM_LABEL = labels.BIOLOGICAL_CLEARANCE_MODEL

    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view, mpl_controller=mpl_controller)
        self.view.new_button.clicked.connect(self.new)
        self.view.delete_button.clicked.connect(self.delete)
        
    def delete(self, _=None):
        item = self.model_items.get_item_by_name(self.view.to_dict()[labels.NAME])
        self.model_items.remove(item)
    
    @property
    def used_clearance_models(self):
        names = [labels.EMPTY_BIOLOGICAL_CLEARANCE]
        names += [source.biological_clearance\
                       for source in self.model.sources_nm]
        
        return list(set(names))
    
    def model_to_view(self, item=None):
        super().model_to_view(item)
        
        self.view.disable_connection(self)
        
        if self.view.list.currentIndex() == 0:
            self.view.set_enabled(False)
        else:
            self.view.set_enabled(True)
            
        self.toggle_delete()
        
        self.view.enable_connection(self)
    
    def toggle_delete(self, _=None):
        item = self.get_item_in_view()
        
        if item is None or item.name in self.used_clearance_models:
            self.view.delete_button.setEnabled(False)
        else:
           
            self.view.delete_button.setEnabled(True) 
            
    def select_item_callback(self, item):
        super().select_item_callback(item)
        
        if item in self.model.sources_nm:            
            clearance_model = self.model.biological_clearance.get_item_by_name(item.biological_clearance)
            self.logger.debug(f'!!! Type {type(self.model.item_selector.selected_item)}')
            self.model_to_view(clearance_model)
            self.logger.debug(f'!!! Type {type(self.model.item_selector.selected_item)}')
            
            
class EditShieldingController(EditNamedModelItemController):
    ITEM_LABEL = labels.SHIELDINGS
    
    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view, mpl_controller=mpl_controller)
        self.view.delete_button.clicked.connect(self.delete)
        self.view.new_button.clicked.connect(self.new)

    # def connect_model(self):
    #     super().connect_model()
        
        
    #     self.model.walls.connect(self,
    #                               self.model.walls.EVENT_ADD_ITEM,
    #                               self.toggle_delete)
        
    #     self.model.walls.connect(self,
    #                               self.model.walls.EVENT_WILL_REMOVE_ITEM,
    #                               self.toggle_delete)
        
    def model_update_callback(self, event_data):
        super().model_update_callback(event_data)
        item, label, old_value, value = event_data
        if label == labels.COLOR or label == labels.NAME:
            # update color icons in list
            self.update_list()
        
    def delete(self, _=None):
        item = self.model_items.get_item_by_name(self.view.to_dict()[labels.NAME])
        self.model_items.remove(item)
      
    @property
    def used_shieldings(self):
        shieldings = [labels.EMPTY_SHIELDING]
        shieldings += [wall.shielding for wall in self.model.walls]
        
        return list(set(shieldings))
    
    
    
    def model_to_view(self, item=None):
        super().model_to_view(item)
        
        self.view.disable_connection(self)
        
        if self.view.list.currentIndex() == 0:
            self.view.set_enabled(False)
        else:
            self.view.set_enabled(True)
            
        self.toggle_delete()
        
        self.view.enable_connection(self)
        
        
    def toggle_delete(self, _=None):
        item = self.get_item_in_view()
        
        if item is None or item.name in self.used_shieldings:
            self.view.delete_button.setEnabled(False)
        else:
           
            self.view.delete_button.setEnabled(True)     
    
    def select_item_callback(self, item):
        super().select_item_callback(item)
        
        if item in self.model.walls:            
            shielding = self.model.shieldings.get_shielding_by_name(item.shielding)
            self.logger.debug(f'!!! Type {type(self.model.item_selector.selected_item)}')
            self.model_to_view(shielding)
            self.logger.debug(f'!!! Type {type(self.model.item_selector.selected_item)}')

    
    def add_list_item(self, model_item):
        icon = qta.icon('fa5s.circle', color=model_item.color)
        self.view.list.addItem(icon, model_item.name)

class EditWallsController(EditModelItemControllerBase):
    ITEM_LABEL = labels.WALLS
    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view, mpl_controller=mpl_controller)

        self.update_scroll_length()
        self.update_shielding_list()
        
        if len(self.model_items) > 0:
            self.model_to_view(self.model_items[0])
            
        self.view.connect(self, self.view.EVENT_SCROLL, self.update_by_scroll)
        
        
    def get_item_in_view(self):
        if len(self.model_items) == 0:
            return None
        else:
            index = self.view.scroll_widget.value()
            if index < (len(self.model_items)):
                return self.model_items[index]
            else:
                raise IndexError()
    
    def item_added(self, item=None):
        index = self.model_items.index(item)
        self.logger.debug(f'New Wall Added {index}!')
        self.update_scroll_length()
        super().item_added(item)
        
    def item_removed(self, item=None):
        self.update_scroll_length()
        super().item_removed(item=item)
        
    def connect_model(self):
        super().connect_model()
        
        self.model.shieldings.connect(self, 
                                      self.model.shieldings.EVENT_UPDATE_ITEM,
                                      self.update_shielding)
        
        # self.model.connect.EVENT_UPDATE_ITEM(self, )
        
        # self.model.shieldings.connect(self, 
        #                               self.model.shieldings.EVENT_ADD_ITEM,
        #                               self.refresh)
        
        # self.model.shieldings.connect(self, 
        #                               self.model.shieldings.EVENT_REMOVE_ITEM,
        #                               self.refresh)
        
        # self.model.shieldings.connect(self,
        #                               self.model.shieldings.EVENT_NAME_UPDATE,
        #                               self.refresh)
        
    def update_shielding(self, event_data):
        item, label, old_value, value = event_data
        if label == labels.COLOR or label == labels.NAME:
            self.update_shielding_list()
        
    # def refresh(self, _=None):
    #     self.update_shielding_list()
        
        
    #     super().refresh()
        
    #     self.update_scroll_length()
        

        
        
    def update_by_scroll(self, index):
        if index < len(self.model_items):
            self.model.item_selector.select_item(self.model_items[index])
    
  
    def update_scroll_length(self):
        
        self.view.scroll_widget.setMaximum(max(0, len(self.model_items)-1))
    
    def model_to_view(self, model=None):
        self.logger.debug('Will Add Wall!')
        self.view.disable_connection(self)
        super().model_to_view(model)
        if model is not None:
            index = self.model_items.index(model)
            safe_set_value_to_widget(self.view.scroll_widget, index)
            index_str = f'Wall index: {str(index)}'
            safe_set_value_to_widget(self.view.index_label, index_str)
        self.view.enable_connection(self)
    # 
    #     if model not in self.model_items:
    #         return
        
    #     #self.view.disable_connection(self)
        
    #     index = self.model_items.index(model)
    #     self.view.set_index(index) 
        
    
    #     shielding = self.model.shieldings.get_shielding_by_name(model.shielding)
    #     index = self.model.shieldings.index(shielding)
    #     self.view.shielding_list.setCurrentIndex(index)
        
    #     super().model_to_view(model)
        
    def update_shielding_list(self, event_data=None):
        item = self.get_item_in_view()
        
        if item is None:
            current_shielding = None
        else:
            current_shielding = item.shielding
        
        self.view.shielding_list.clear()
        
        for item in self.model.shieldings:
            icon = qta.icon('fa5s.circle', color=item.color)
            self.view.shielding_list.addItem(icon, item.name)

        if current_shielding is not None:
            safe_set_value_to_widget(self.view.shielding_list, current_shielding)

       
           
    # def draw(self, event_data=None):
    #     # deselect zoom pan if selected
    #     self.mpl_controller.view.toolbar.deselect()
        
    #     item = self.model_items.add_new_item()
        
        
    #     # takes few ms for mpl to plot and be able to return line item

    #     line = self.mpl_controller.mpl_items.get_mpl_item(item)

    #     self.drawer = LineDrawer(mpl_controller=self.mpl_controller,
    #                              line=line)
                            
        
    #     def draw_finished(vertices):
        
    #         item.vertices = vertices
            
    #         self.model.selected_item = item

    #     self.drawer.connect(self, self.drawer.EVENT_DRAW_FINISHED, 
    #                         draw_finished)
        
   
      
        
        