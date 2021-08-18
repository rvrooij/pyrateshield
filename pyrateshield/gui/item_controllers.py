
from pyrateshield import labels
from pyrateshield.gui.item_views import EditCriticalPointsView, EditSourcesNMView, EditWallsView
from pyrateshield.model_items import CriticalPoint, SourceNM, Wall
from pyrateshield.model_items import Constants
CONSTANTS = Constants()

class EditItemControllerBase:
    _active_item = None
    _default_name = 'Item'
    
    def __init__(self, model=None, view=None):
        self.model = model
        self.view = view
        self.update_list()
    
        if len(model) > 0:
            self.active_item = self.model[0]
        else:
            self.active_item = None
            
        self.view.save_button.clicked.connect(self.save)
        self.view.delete_button.clicked.connect(self.delete)
        
        self.view.new_button.clicked.connect(self.new)
        self.view.undo_button.clicked.connect(self.undo)
        
        self.view.list.activated.connect(self.list_selection_callback)
    
    def set_item_to_view(self, item):
        raise NotImplementedError
        
    def get_item_by_name(self, name):
        
        if name not in self.item_names:
            raise KeyError(f'No point with name: {name}')

        return self.model[self.item_names.index(name)]
        
    def get_new_item(self, name=None):
        raise NotImplementedError()
        
    @property
    def item_names(self):
        return [item.name for item in self.model]
        
    def update_list(self):
        self.view.list.clear()
        
        for name in self.item_names:
            self.view.list.addItem(name)
            
        if self.active_item in self.model:
            self.set_item_to_view(self.active_item)
        else:
            if len(self.model) > 0:
                self.active_item = self.model[0]
            else:
                self.active_item = None
        
    def delete(self):
        if len(self.model) > 0:
            self.model.remove(self.active_item)
            self.update_list()
        
       
    def new(self):
        self.model.append(self.get_new_item())
        self.update_list()
        self.active_item = self.model[-1]
        
    def undo(self):
        self.set_item_to_view(self.active_item)
            
    def save(self):
        self.update_active_item_from_view()
        
        
    @property
    def selected_list_item(self):
         selected_item_text = self.view.list.currentText()
         return self.get_item_by_name(selected_item_text)
     
    def list_selection_callback(self):
        self.active_item = self.selected_list_item
        
    @property
    def active_item(self):
        return self._active_item
    
    @active_item.setter
    def active_item(self, item):
        if item is None:
            self.view.clear()
            self._active_item = None
            
        elif item is not self._active_item:
            if item not in self.model:
                raise ValueError(f'Item not in model: {item.name}')
            self.set_item_to_view(item)
            self._active_item = item
        
    def get_new_name(self):
        new_name =  self._default_name + ' 1'
        i = 1
        while new_name in self.item_names:
            i += 1
            new_name =self._default_name + ' '  + str(i)
        return new_name     
            

class EditWallsController(EditItemControllerBase):
    _default_name = 'New Wall'
    _wall = 'Wall'
    
    def __init__(self, model=None, view=None, shieldings=None):
        if view is None:
            view = EditWallsView()
        if model is None:
            model = []
        if shieldings is None:
            shieldings = []
        super().__init__(model=model, view=view)

        self.shieldings = shieldings
        
        
        self.update_shieldings()
        
        
        
    def update_shieldings(self):
        for shielding in self.shieldings:
            print(f"adding {shielding.name}")
            self.view.shielding_input.addItem(shielding.name)
        
    def get_new_item(self, name=None):
        new_wall = Wall()
        new_wall.vertices = [[0,0], [0, 0]]
        new_wall.shielding = self.shieldings[0].name
        return new_wall
    
    @property
    def item_names(self):
        return [self._wall + ' ' + str(i+1) for i, _ in enumerate(self.model)]
    
    def name_for_item(self, item):
        return self._wall + ' ' + str(self.model.index(item) + 1)
    
    
    def set_item_to_view(self, item):
        self.view.list.setCurrentIndex(self.view.list.findText(self.name_for_item(item)))
        
        self.current_item = item
        self.view.name_input.setText(self.name_for_item(item))
        
        self.view.X.setValue(item.vertices[0][0])
        self.view.Y.setValue(item.vertices[0][1])
        
        self.view.X2.setValue(item.vertices[1][0])
        self.view.Y2.setValue(item.vertices[1][1])
        
        
        self.view.shielding_input.setCurrentIndex(self.view.shielding_input.findText(item.shielding))
        
        
    def update_active_item_from_view(self):
        self.active_item.vertices[0][0] = self.view.X.value()
        self.active_item.vertices[0][1] = self.view.Y.value()
        self.active_item.vertices[1][0] = self.view.X2.value()
        self.active_item.vertices[1][1] = self.view.Y2.value()
        self.active_item.shielding = self.view.shieding_input.currentText()
        
        
        
        
        


class EditCriticalPointsController(EditItemControllerBase):
    _default_name = 'New Criticial Point'
    
    def __init__(self, model=None, view=None):
        if view is None:
            view = EditCriticalPointsView()
        if model is None:
            model = []
            
        super().__init__(model=model, view=view)
             
    def set_item_to_view(self, item):
        self.view.list.setCurrentIndex(self.view.list.findText(item.name))
        self.current_item = item
        self.view.name_input.setText(item.name)
        self.view.occupancy_factor_input.setValue(item.occupancy_factor)
        self.view.set_position(item.position)
                
    def update_active_item_from_view(self):
        self.active_item.name = self.view.name_input.text()
        self.active_item.position = [self.view.X.value(), self.view.Y.value()]
        self.active_item.occupancy_factor =\
        self.active_item.occupancy_factor_input.value()
        
    def get_new_item(self, name=None):
        if name is None:
            name = self.get_new_name()
        new_point = CriticalPoint()
        new_point.name = name
        new_point.position = [0, 0]
        new_point.occupancy_factor = 1
        return new_point
    
class EditSourcesNMController(EditItemControllerBase):
    _default_name = "Source NM"
    def __init__(self, model=None, view=None):
        if view is None:
            view = EditSourcesNMView()
        if model is None:
            model = []
            
        super().__init__(model=model, view=view)
    
    def set_item_to_view(self, item):
        self.view.list.setCurrentIndex(self.view.list.findText(item.name))
        self.view.name_input.setText(item.name)
        self.view.X.setValue(item.position[0])
        self.view.Y.setValue(item.position[1])
        
        self.view.duration.setValue(item.duration)
        self.view.activity.setValue(item.activity)
        
        self.view.isotope_input.setCurrentIndex(self.view.isotope_input.findText(item.isotope.name))
        
        self.view.self_shielding_input.setCurrentIndex(self.view.self_shielding_input.findText(item.self_shielding))
        self.view.number_of_exams_input.setValue(item.number_of_exams)
        
        self.view.decay_correction.setChecked(item.apply_decay_correction)
        self.view.biological_decay.setChecked(item.apply_decay_correction)
        
        self.view.isotope_halflife_value.setText(str(item.isotope.half_life))
        self.view.biological_halflife_value.setValue(item.biological_halflife_hours)
   
    def get_new_item(self, name=None):
        if name is None:
            name = self.get_new_name()
        
        new_source = SourceNM()
        new_source.name = name
        new_source.position = [0, 0]
        new_source.duration = 0
        new_source.activity = 0
        new_source.isotope = CONSTANTS.isotopes[0].name
        new_source.self_shielding = CONSTANTS.isotopes[0].self_shielding_options[0]
        new_source.number_of_exams = 0
        new_source.biological_halflife_hours = 0
        new_source.apply_biological_decay = False
        new_source.apply_decay_correction = False
        return new_source
        
        
        
        
        
        
    def update_active_item_from_view(self):
        self.active_item.name = self.view.name_input.text()
        self.active_item.position = [self.view.X.value(), self.view.Y.value()]
        self.active_item.duration = self.view.duration.value()
        self.active_item.activity =  self.view.activity.value()
        self.active_item.isotope = self.view.isotope_input.currentText()
        self.active_item.shielding = self.view.self_shielding_input.currentText()
        self.active_item.number_of_exams = self.view.number_of_exams_input.value()
        self.active_item.apply_decay_correction = self.view.decay_correction.isChecked()
        self.active_item.apply_biological_decay = self.view.biological_decay.isChecked()
        self.active_item.biological_halflife_hours = self.view.biological_halflife_value.value()
        


        
        