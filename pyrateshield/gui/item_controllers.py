from PyQt5.QtWidgets  import QColorDialog, QFileDialog
from pyrateshield import labels, Logger
from pyrateshield.gui.mpl_view import LineDrawer, PointClicker
from pyrateshield.gui.item_views import EditCriticalPointsView, EditSourcesNMView, EditWallsView, EditShieldingView
from pyrateshield.model_items import CriticalPoint, SourceNM, Wall, Shielding, SourceCT, SourceXray
from pyrateshield.model_items import Constants
from pyrateshield.model import Model

import matplotlib.pyplot as plt
import numpy as np
import math
import os
import pickle
import yaml

CONSTANTS = Constants()

LOG_LEVEL = Logger.LEVEL_DEBUG

def ask_existing_file(title, extensions):
    filedialog = QFileDialog()
    filedialog.setFileMode(QFileDialog.ExistingFile)
    file = str(QFileDialog.getOpenFileName(filedialog, title, "",
                                           extensions)[0])
    
    return file

def ask_new_file(title, extensions):
    filedialog = QFileDialog()
    filedialog.setFileMode(QFileDialog.ExistingFile)
    file = str(QFileDialog.getSaveFileName(filedialog, title, "",
                                           extensions)[0])
    
    return file
    
class ModelUpdateController:
    _model = None
    
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        self._model = model
        self.model_to_view()
    
    def model_to_view(self):
        raise NotImplementedError


class PreferenceController(ModelUpdateController):
    def __init__(self, model=None, view=None):
        
        self.view = view
        print(model)
        self.model = model
        self.view.pyshield_button.toggled.connect(self.select_engine)
        self.view.radtracer_button.toggled.connect(self.select_engine)

        

    def model_to_view(self):
        if self.model.dose_map.engine == labels.PYSHIELD:
            self.view.pyshield_button.setChecked(True)
        elif self.model.dose_map.engine == labels.RADTRACER:
            self.view.radtracer_button.setChecked(True)
        else:
            raise ValueError(self.model.dose_map.engine)
            

    def select_engine(self):
        
        if self.view.pyshield_button.isChecked():
            self.model.dose_map.engine  = labels.PYSHIELD
        elif self.view.radtracer_button.isChecked():
            self.model.dose_map.engine  = labels.RADTRACER
        print(f'Toggle {self.dose_map.engine}')


class LoadSaveController(ModelUpdateController):
    def __init__(self, model=None, view=None):
        self.model = model
        self.view = view
        
        self.view.load_project_button.clicked.connect(self.load)
        self.view.save_project_button.clicked.connect(self.save)
        self.view.new_project_button.clicked.connect(self.new)
        
        self.view.save_yaml_button.clicked.connect(self.save_yaml)
        self.view.load_yaml_button.clicked.connect(self.load_yaml)
        
    def model_to_view(self):
        pass 
        
    def new(self):
        new_model = Model()
        self.view.new_project_loaded.emit(new_model)
        
    def load(self):
        file = ask_existing_file("Select Project File", 
                                 "PyrateShield Projects (*.psp)")
        if isinstance(file, str) and file != '' and os.path.exists(file):
            new_model = Model.load_from_project_file(file)
            self.view.new_project_loaded.emit(new_model)
        
    def save(self): 
        file = ask_new_file("Select Project File", 
                                 "PyrateShield Projects (*.psp)")
        
        if isinstance(file, str) and file != '':
            self.model.save_to_project_file(file)
    
    def load_yaml(self):
        filename = ask_existing_file("Select Yaml File", 
                                 "yaml (*.yml)")
        if isinstance(filename, str) and filename != '':
            with open(filename, 'r') as file:
                contents = yaml.safe_load(file)
            
            new_model = Model.from_dict(contents)
            
            if new_model.floor_plan.image is None:
                new_model.floor_plan = self.model.floor_plan
            self.view.new_project_loaded.emit(new_model)
        
    def save_yaml(self):
        filename = ask_new_file("Select Yaml File", 
                                 "yaml (*.yml)")
        
        if isinstance(filename, str) and filename != '':
            with open(filename, 'w') as file:
                yaml.dump(self.model.to_dict(), file)
        
            
        
class EditFloorplanController:
    _default_empty_size_y = 1E2 # empty canvas number of pixels in y
    _default_empty_size_cm = (1E4, 1E4) # default new size in cm
    
    
    def __init__(self, view=None, model=None):
        self.view = view
        self.model = model
        self.view.confirm_button.clicked.connect(self.confirm)
        self.view.image_button.clicked.connect(self.select_image)  
        self.model_to_view()
        
    def model_to_view(self):
        self.view.x.setValue(self._default_empty_size_cm[0])
        self.view.y.setValue(self._default_empty_size_cm[1])
        
        
        if self.model.filename is not None:
            self.view.image_label.setText(self.model.filename)
            self.view.set_choose_image()
        else:
            self.view.set_choose_empty()
        if self.model.image is not None:
            nx = round(self.model.extent[1] - self.model.extent[0])
            ny = round(self.model.extent[3] - self.model.extent[2])
            
            self.view.x.setValue(nx)
            self.view.y.setValue(ny)
                
            
    def confirm(self):
        if self.view.choose_image.isChecked():
            self.load_image()
        elif self.view.choose_empty.isChecked():
            self.load_empty()
            
    def select_image(self):
        file = self.ask_image_file("Select bitmap image")
        if isinstance(file, str) and file != '' and os.path.exists(file):
            self.view.image_label.setText(file)
        
    
    def load_image(self):
        file = self.view.image_label.text()
        
        if isinstance(file, str) and file != '' and os.path.exists(file):
            if self.model.filename != file:
                self.model.filename = file
                
                if not self.view.keep_geometry.isChecked():
                    self.model.pixel_size_cm = 1
                    self.model.origin_cm = (0, 0)
                
                self.view.floorplan_changed.emit()
                
    def load_empty(self):
        shape_cm = (int(self.view.x.value()), int(self.view.y.value()))
        
        if not self.view.keep_geometry.isChecked():
            pixel_size = shape_cm[1] / self._default_empty_size_y
            origin = (0, 0)
        else:
            pixel_size = self.model.pixel_size_cm
            origin = self.model.origin_cm
        
        # rounds pixels in x down, should not matter for large arrays
        shape_pixels = (int(shape_cm[0]/ pixel_size), 
                        int(shape_cm[1] / pixel_size))


        empty_canvas = np.ones(shape_pixels)
    
        self.model.image = empty_canvas
        self.model.origin_cm = origin
        self.model.pixel_size_cm = pixel_size
        
        self.view.floorplan_changed.emit()
        
            
        
    def ask_image_file(self, title):
        extensions = "Image Files (*.png *.jpg *.jpeg, *.tiff, *.bmp)"
        return ask_existing_file(title, extensions)
    

    
    

class EditOriginController:

    def __init__(self, view=None, model=None, mpl_controller=None):
        self.view = view
        self.model = model
        self.mpl_controller = mpl_controller

        
        
        self.view.measure_button.clicked.connect(self.measure)
        
        
        self.view.confirm_fixed.clicked.connect(self.confirm_fixed)
        self.view.confirm_moving.clicked.connect(self.confirm_moving)
        
    def get_new_origin(self):
        return (self.view.get_position()[0],
                self.view.get_position()[1])
     
    def model_to_view(self):
        self.view.set_position(self.model.floor_plan.origin_cm)
        
    def measure(self):
        self.point_clicker = PointClicker(self.mpl_controller)
        self.point_clicker.point_selected.connect(self.set_position)

        
    def set_position(self, position):
        origin = self.model.floor_plan.origin_cm
        
        new_origin = [origin[0] + position[0],
                      origin[1] + position[1]]
        
        self.view.set_position(new_origin)
        
        dx = new_origin[0]  - origin[0]
        dy = new_origin[1]  - origin[1]
        
        self.mpl_controller.origin_point.set_xdata(dx)
        self.mpl_controller.origin_point.set_xdata(dy)
        self.mpl_controller.view.update()
        
        

    def confirm_fixed(self):
        origin = self.model.floor_plan.origin_cm
        
        shiftx = origin[0] - self.get_new_origin()[0] 
        shifty = origin[1] - self.get_new_origin()[1] 
        
        for wall in self.model.walls:
            wall.vertices[0][0] += shiftx
            wall.vertices[1][0] += shiftx
            wall.vertices[0][1] += shifty
            wall.vertices[1][1] += shifty
            
        for item in self.model.critical_points + self.model.sources_nm\
            + self.model.sources_ct + self.model.sources_ct:
                item.position[0] -= shiftx   
                item.position[1] -= shifty
 
        self.model.floor_plan.origin_cm = self.get_new_origin()
        
        self.view.origin_changed.emit()
    
    def confirm_moving(self):
        new_origin = self.view.get_position()
        self.model.floor_plan.origin_cm = new_origin
      
        self.view.origin_changed.emit()
        
    
    
        
class EditPixelSizeController:

    def __init__(self, view=None, model=None, mpl_controller=None):
        self.view = view
        self.model = model
        self.mpl_controller = mpl_controller
        
        self.view.measure_button.clicked.connect(self.measure)
        self.view.confirm_button.clicked.connect(self.confirm_pixel_size)
        callback = self.update_by_real_distance
        self.view.physical_distance.editingFinished.connect(callback)
        
        self.model_to_view()
        
    @property
    def line(self):
        if self.mpl_controller is None:
            return None
        else:
            return self.mpl_controller.scale_line
        
    def update_by_real_distance(self):
        if self.view.choose_measured.isChecked():
            try:
                real_distance = float(self.view.physical_distance.text())
            except:
                real_distance = 0
                
            try:
                pixel_distance = float(self.view.pixel_distance.text())
            except:
                pixel_distance = 0
                
            if pixel_distance > 0 and real_distance > 0:
                pixel_size = real_distance / pixel_distance
                pixel_size = round(pixel_size, 2)
                self.view.pixel_size.setText(str(pixel_size))
                
    def update_by_line(self, vv):
        distance_cm = np.sqrt((vv[0][0]-vv[1][0])**2 + (vv[0][1]-vv[1][1])**2)
        
        
        try:
            pixel_size = float(self.view.pixel_size.text())
        except:
            pixel_size = 0
        
        if distance_cm == 0 or pixel_size == 0:
            return
        
        distance_pixels = distance_cm / pixel_size
        
        distance_pixels = round(distance_pixels, 1)
        
        
        self.view.pixel_distance.setText(str(distance_pixels))
            
            
    def model_to_view(self):
        if self.model.pixel_size_method == labels.FIXED:
            
            self.view.choose_measured.setChecked(False)
            self.view.choose_fixed.setChecked(True)
            self.view.pixel_size.setText(str(self.model.pixel_size_cm))
            
            if self.line is not None:
                self.line.set_visible(False)
                self.mpl_controller.view.update()
                
            self.view.set_choose_fixed()
            
        elif self.model.pixel_size_method == labels.MEASURED:
            
            self.view.choose_measured.setChecked(True)
            self.view.choose_fixed.setChecked(False)
            
            distance = self.model.real_world_distance_cm
            self.view.physical_distance.setText(str(distance))
            
            self.view.pixel_distance.setText(self.model.pixel_distance)
            
            vv = self.model.scale_vertices_cm
            
            
            if self.line is not None:
                self.line.set_xdata([vv[0][0], vv[1][0]])
                self.line.set_ydata([vv[1][0], vv[1][1]])
                self.line.set_visible(True)
                self.mpl_controller.view.update()
            self.view.set_choose_measured()
    

    def update_model(self, vertices=None):
        old_size = self.model.pixel_size_cm
        
        
        if self.view.choose_measured.isChecked():
            self.model.pixel_size_method = labels.MEASURED
            
            try:
                distance = float(self.view.physical_distance.text())
            except:
                distance = None
            
            
            xx = self.line.get_xdata()
            yy = self.line.get_ydata()
            oo = self.model.origin_cm
        
            vvp = [[(xx[0] + oo[0]) / old_size, (yy[0] + oo[1]) / old_size],
                   [(xx[1] + oo[0]) / old_size, (yy[1] + oo[1]) / old_size]]
            
    
            self.model.scale_vertices_pixels = vvp
            
     
            self.model.real_world_distance_cm = distance
      
            
            
            if self.model.pixel_distance == 0:
                raise ValueError()
            
      

        elif self.view.choose_fixed.isChecked():            
            self.model.pixel_size_method = labels.FIXED
            
            try:
                pixel_size = float(self.view.pixel_size.text())
            except:
                pixel_size = None
                
            if pixel_size is not None:
    
                self.model.pixel_size_cm = pixel_size
        
        if self.model.pixel_size_cm != old_size:
            self.view.pixel_size_changed.emit()
                
        
    def confirm_pixel_size(self):
        self.update_model()
        self.mpl_controller.remove_scale_line()
        self.view.pixel_size_changed.emit()

    def measure(self):
        self.mpl_controller.view.update()
        
        self.drawer = LineDrawer(self.mpl_controller, 
                                 self.mpl_controller.scale_line)
        self.drawer.draw_finished.connect(self.update_by_line)
        
        

class EditListItemControllerBase(Logger):
    _active_item = None
    _default_name = 'Item'
    model_class = None

    def __init__(self, model=None, view=None):
        if model is None:
            model = self.model_class()
            
        Logger.__init__(self, log_level=LOG_LEVEL)
            
        
        self.view = view
        self.model = model

        self.view.save_button.clicked.connect(self.save)
        self.view.delete_button.clicked.connect(self.delete)
        
        self.view.new_button.clicked.connect(self.new)
        self.view.undo_button.clicked.connect(self.undo)
        
        self.view.list.activated.connect(self.list_selection_callback)
        
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        self._active_item = None
        self._model = model
        self.update_view_list()
        if self._model is not None and len(self._model) > 0:
            self.active_item = self._model[0]
            
    @property
    def active_item(self):
        return self._active_item
    
    @active_item.setter
    def active_item(self, item):
        
        self.logger.debug(str(item))
        self.logger.debug(f'New item of type: {type(item)}')
     
        if item is self._active_item: 
            self.logger.debug('Item already set as active item!')
            return
        
        if item is None:
            self.logger.debug('Item set to None clearing view')
            self.view.clear()
            self._active_item = None
        else:
            if item not in self.model:
                # will not happen just for debugging
                raise ValueError(f'Item not in model: {item.name}')
                
            self._active_item = item    
            self.model_to_view()
            
            
     
    def model_to_view(self, item=None):
        if item is None:
            item = self.active_item
        if item is not None:
            self.view.from_dict(item.to_dict())
        else:
            self.view.clear()
        
        
    def update_active_item_from_view(self):
        dct = self.view.to_dict()

        dct[labels.NAME] = self.force_unique_name(dct[labels.NAME])
        self.active_item.update_by_dict(dct)
        self.update_view_list()
        self.view.active_item_update.emit(self.active_item)
        
        
    def force_unique_name(self, name):
        non_active_items = [item for item in self.model\
                            if item is not self.active_item]
        
        non_active_names = [item.name for item in non_active_items]
        
        if name in non_active_names:
            # TODO Msg box in future or so below keeps model consistent
            name = self.get_new_name()
        return name

    def get_item_by_name(self, name):
        if name not in self.item_names:
            raise KeyError(f'No item with name: {name}')

        return self.model[self.item_names.index(name)]
        
    def get_new_item(self):
        item = self.model_class()
        item.name = self.get_new_name()
        return item
        
    @property
    def item_names(self):
        return [item.name for item in self.model]
        
    def update_view_list(self):
        self.view.list_items = self.item_names

        
    def delete(self):
        if self.active_item is None:
            # nothing to delete
            return
       
        # index of item one index lower than item that will be deleted
        index = self.model.index(self.active_item)
        
        if index > 0:
            index -= 1
        
        #notify delete
        self.view.delete_item.emit(self.active_item)
        self.model.remove(self.active_item)

        if len(self.model) > 0:
            self.active_item = self.model[index]
        if len(self.model) == 0:
            self.active_item = None
            
       
    def new(self):
        self.model.append(self.get_new_item())
        self.update_view_list()
        self.active_item = self.model[-1]
        self.view.new_item.emit(self.active_item)
        
    def undo(self):
        self.model_to_view(self.active_item)
        self.view.active_item_update.emit(self.active_item)
        
            
    def save(self):
        self.update_active_item_from_view()
        self.view.active_item_update.emit(self.active_item)
        
        
    @property
    def selected_list_item(self):
         selected_item_text = self.view.list.currentText()
         return self.get_item_by_name(selected_item_text)
     
    def list_selection_callback(self):
        self.active_item = self.selected_list_item
        

        
    def get_new_name(self):
        new_name =  self._default_name + ' 1'
        i = 1
        while new_name in self.item_names:
            i += 1
            new_name =self._default_name + ' '  + str(i)
        return new_name     
    
class EditPositionListItemControllerBase(EditListItemControllerBase):
    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view)
        
        self.view.position_button.clicked.connect(self.ask_position)
        self.mpl_controller = mpl_controller
        
    def ask_position(self):
        self.point_clicker = PointClicker(self.mpl_controller)
        self.point_clicker.point_selected.connect(self.set_position)
        
    def set_position(self, position):
        if len(self.model) == 0:
            self.new()
        self.active_item.position = position # TODO Handle valid positions in model
        self.view.set_position(self.active_item.position)
       
        self.view.active_item_update.emit(self.active_item)
        

class EditSourceCTController(EditPositionListItemControllerBase):
    _default_name = 'SourceCT'
    model_class = SourceCT
    

        
class EditSourceXrayController(EditPositionListItemControllerBase):
    _default_name = 'SourceXray'
    model_class = SourceXray
        

    
class EditShieldingController(EditListItemControllerBase):
    _default_name = 'New Shielding'
    model_class = Shielding
    
    def __init__(self,  model=None, view=None, walls=None):

        self.walls = walls
        
        super().__init__(model=model, view=view)
        
           
    @property
    def used_shieldings(self):
        return [wall.shielding for wall in self.walls]
    
    
    def model_to_view(self, item=None):
        super().model_to_view(item)
        
        # prevent deleting shieldings that are used by walls
        if item is not None:
            if item.name in self.used_shieldings:
                self.view.delete_button.setEnabled(False)
            else:
                self.view.delete_button.setEnabled(True)
            
   


class EditWallsController(EditPositionListItemControllerBase):
    _default_name = 'New Wall'
    _wall = 'Wall'
    model_class = Wall
    _line = None
    _shieldings = None
    default_format = {'color': 'k', 
                      'linewidth': '3',
                      'linestyle': '--'}
    
    def __init__(self, model=None, view=None, shieldings=None, mpl_controller=None):
        super().__init__(model=model, view=view, mpl_controller=mpl_controller)

        self.shieldings = shieldings

    
        self.view.position_button.clicked.connect(lambda: self.ask_position(0))
        self.view.position_2_button.clicked.connect(lambda: self.ask_position(1))
        self.view.draw_button.clicked.connect(self.draw)
        
    @property
    def shieldings(self):
        if self._shieldings is None:
            self._shieldings = []
        return self._shieldings
    
    @shieldings.setter
    def shieldings(self, shieldings):
        self._shieldings = shieldings
        self.update_shieldings()
    
    def update_shieldings(self):
        self.view.shieldings = [item.name for item in self.shieldings]
        
    @property
    def safe_formatting(self):
        if self.shielding is None:
            return self.default_format
        else:
            return {'color': self.shielding.color,
                    'linewidth': self.shielding.linewidth}
        
    def draw(self):
        if len(self.model) == 0 and self.active_item is None:
            self.new()
        elif self.active_item is None:
            # should / will not happen
            raise RuntimeError('Invalid GUI state')

        line = self.mpl_controller.model_to_mpl[self.active_item]
        
        self.drawer = LineDrawer(mpl_controller=self.mpl_controller,
                                 line=line)
                            
        #self.drawer.draw_start.connect(draw_start)
        
        def draw_finished(vertices):
            self.active_item.vertices = vertices

        self.drawer.draw_finished.connect(draw_finished)
    
    @property
    def shielding(self):
        if self.active_item is None or len(self.shieldings) == 0:
            return None
        else:
            return [item for item in self.shieldings\
                    if item.name == self.active_item.shielding][0]
            
    def get_new_item(self):
        item = super().get_new_item()
        if len(self.shieldings) > 0:
            item.shielding = self.shieldings[0].name
        else:
            item.shielding = None
        return item
            
        
    def update_active_item_from_view(self):
        dct = self.view.to_dict()
        self.active_item.update_by_dict(dct)
        self.update_view_list()
        
    def model_to_view(self, item=None):
        # Walls do not have names generate here a name and pass to view
        if item is None:
            item = self.active_item
            
        if item is None:
            self.view.clear()
        else:
            dct = item.to_dict()
            dct[labels.NAME] = self.name_for_item(item)
            self.view.from_dict(dct)
        
    def ask_position(self, index):
        callback = lambda position: self.set_position(position, index)
        self.point_clicker = PointClicker(self.mpl_controller)
        self.point_clicker.point_selected.connect(callback)
     
    def set_position(self, position, index):
        if len(self.model) == 0:
            self.new()
        self.active_item.vertices[index] = position
        self.view.set_position(self.active_item.vertices)
       
        self.view.active_item_update.emit(self.active_item)
           
    @property
    def item_names(self):
        return [self._wall + ' ' + str(i+1) for i, _ in enumerate(self.model)]
    
    def name_for_item(self, item):
        return self._wall + ' ' + str(self.model.index(item) + 1)
    
    

        
        


class EditCriticalPointsController(EditPositionListItemControllerBase):
    _default_name = 'New Criticial Point'
    model_class = CriticalPoint
    


    
class EditSourcesNMController(EditPositionListItemControllerBase):
    _default_name = "Source NM"
    model_class = SourceNM
    




        
        
