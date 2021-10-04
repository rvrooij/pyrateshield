from PyQt5.QtWidgets  import QColorDialog, QFileDialog
from pyrateshield import labels, Logger
from pyrateshield.gui.mpl_view import LineDrawer, PointClicker
from pyrateshield.gui.item_views import EditCriticalPointsView, EditSourcesNMView, EditWallsView, EditShieldingView
from pyrateshield.model_items import CriticalPoint, SourceNM, Wall, Shielding, SourceCT, SourceXray
from pyrateshield.model_items import Constants, ModelItem
from pyrateshield.model import Model, ModelItems

import matplotlib.pyplot as plt
import numpy as np
import math
import os
import pickle
import yaml

CONSTANTS = Constants()

LOG_LEVEL = Logger.LEVEL_INFO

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
        if self.model.dosemap.engine == labels.PYSHIELD:
            self.view.pyshield_button.setChecked(True)
        elif self.model.dosemap.engine == labels.RADTRACER:
            self.view.radtracer_button.setChecked(True)
        else:
            raise ValueError(self.model.dosemap.engine)
            

    def select_engine(self):
        
        if self.view.pyshield_button.isChecked():
            self.model.dosemap.engine  = labels.PYSHIELD
        elif self.view.radtracer_button.isChecked():
            self.model.dosemap.engine  = labels.RADTRACER
        print(f'Toggle {self.dosemap.engine}')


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
            
            if new_model.floorplan.image is None:
                new_model.floorplan = self.model.floorplan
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
        self.view.set_position(self.model.floorplan.origin_cm)
        
    def measure(self):
        self.point_clicker = PointClicker(self.mpl_controller)
        self.point_clicker.connect(self, self.point_clicker.EVENT_POINT_CLICKED,
                                   self.set_position)

        
    def set_position(self, position):
        origin = self.model.floorplan.origin_cm
        
        new_origin = [origin[0] + position[0],
                      origin[1] + position[1]]
        
        self.view.set_position(new_origin)
        
        dx = new_origin[0]  - origin[0]
        dy = new_origin[1]  - origin[1]
        
        self.mpl_controller.origin_point.set_xdata(dx)
        self.mpl_controller.origin_point.set_xdata(dy)
        self.mpl_controller.draw()
        
        

    def confirm_fixed(self):
        origin = self.model.floorplan.origin_cm
        
        shiftx = origin[0] - self.get_new_origin()[0] 
        shifty = origin[1] - self.get_new_origin()[1] 
        
        for wall in self.model.walls:
            wall.vertices[0][0] += shiftx
            wall.vertices[1][0] += shiftx
            wall.vertices[0][1] += shifty
            wall.vertices[1][1] += shifty
        
        containers = [self.model.critical_points, self.model.sources_nm,
                      self.model.sources_ct, self.model.sources_ct]
        
        for container in containers:
            for item in container:
                    item.position[0] -= shiftx   
                    item.position[1] -= shifty
 
        self.model.floorplan.origin_cm = self.get_new_origin()
        
        self.view.origin_changed.emit()
    
    def confirm_moving(self):
        new_origin = self.view.get_position()
        self.model.floorplan.origin_cm = new_origin
      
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
                self.mpl_controller.draw()
                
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
                self.mpl_controller.draw()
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
        self.mpl_controller.draw()
        
        self.drawer = LineDrawer(self.mpl_controller, 
                                 self.mpl_controller.pixel_size.mpl_item)
        self.drawer.connect(self, self.drawer.EVENT_DRAW_FINISHED, self.update_by_line)
        
        

class EditListItemControllerBase(Logger):
    _default_name = 'Item'
    model_class = None

    def __init__(self, model=None, view=None):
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
        self._model = model
        
        self.model.connect(self, self.model.EVENT_REMOVE_ITEM,
                           self.update_view_list)
        
        self.model.connect(self, self.model.EVENT_ADD_ITEM,
                           self.update_view_list)
        
        self.model.connect(self, self.model.EVENT_UPDATE_ITEM,
                           self.update)
        
        self.model.connect(self, self.model.EVENT_SELECT_ITEM,
                           self.model_to_view)


        self.update()
        
        
     
    def update(self, event_data=None):
        self.update_view_list()
        self.model_to_view(self.model.selected_item)
            
    def model_to_view(self, item=None):
        self.logger.debug('Updating view!')
        if item is None:
            self.view.clear()
        else:
            self.view.from_dict(item.to_dict())
    

    def get_item_by_name(self, name):
        if name not in self.item_names:
            raise KeyError(f'No item with name: {name}')

        return self.model[self.item_names.index(name)]
        
    
        
    @property
    def item_names(self):
        return [item.name for item in self.model]
        
    def update_view_list(self, event_data=None):
        self.view.list_items = self.item_names
        
    def new(self):
        new_item = self.model.add_new_item()
        self.model.selected_item = new_item
        
    def undo(self):
        pass

        
    def save(self):
        print('Saving!!!')
        self.model.selected_item.update_by_dict(self.view.to_dict())
        
    def delete(self):
        if self.model.selected_item is not None:
            del self.model[self.model.index(self.model.selected_item)]

    def list_selection_callback(self):
        selected_item_text = self.view.list.currentText()
        model_item = self.get_item_by_name(selected_item_text)
        self.model.selected_item = model_item
        
    
    
class EditPositionListItemControllerBase(EditListItemControllerBase):
    def __init__(self, model=None, view=None, mpl_controller=None):
        super().__init__(model=model, view=view)
        
        self.view.position_button.clicked.connect(self.ask_position)
        self.mpl_controller = mpl_controller
        
    def ask_position(self):
        self.point_clicker = PointClicker(self.mpl_controller)
        self.point_clicker.connect(self, self.point_clicker.EVENT_POINT_CLICKED,
                                   self.set_position)
        
    def set_position(self, position):
        if len(self.model) == 0:
            self.new()
        self.model.selected_item.position = position # TODO Handle valid positions in model
    
        

class EditSourceCTController(EditPositionListItemControllerBase):
    pass
    

        
class EditSourceXrayController(EditPositionListItemControllerBase):
    pass
        

    
class EditShieldingController(EditListItemControllerBase):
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

        self.update_shieldings()
        
    def new(self):
        shielding = self.shieldings[0].name
        item = self.model.add_new_item(shielding=shielding)
        self.model.selected_item = item
        
    @property
    def shieldings(self):
        if self._shieldings is None:
            self._shieldings = ModelItems([])
        return self._shieldings
    
    @shieldings.setter
    def shieldings(self, shieldings):
        self._shieldings = shieldings
        
        for event in (self.shieldings.EVENT_UPDATE_ITEM,
                      self.shieldings.EVENT_ADD_ITEM,
                      self.shieldings.EVENT_REMOVE_ITEM):
            self.shieldings.connect(self, event, self.update_shieldings)
        
        
        self.update_shieldings()
    
    
    
    
    
    def update_shieldings(self, event_data=None):
        self.view.shieldings = [item.name for item in self.shieldings]
        
    @property
    def safe_formatting(self):
        if self.shielding is None:
            return self.default_format
        else:
            return {'color': self.shielding.color,
                    'linewidth': self.shielding.linewidth}
        
    def draw(self):
        if len(self.model) == 0 or self.model.selected_item is None:
            item = self.model.add_new_item()
        else:
            item = self.model.selected_item
        
        line = self.mpl_controller.mpl_items.get_mpl_item(item)
        
        self.drawer = LineDrawer(mpl_controller=self.mpl_controller,
                                 line=line)
                            
        
        
        def draw_finished(vertices):
            print('Finished!!')
            item.vertices = vertices

        self.drawer.connect(self, self.drawer.EVENT_DRAW_FINISHED, 
                            draw_finished)
    
    @property
    def shielding(self):
        if self.model.selected_item is None or len(self.shieldings) == 0:
            return None
        else:
            return [item for item in self.shieldings\
                    if item.name == self.model.selected_item.shielding][0]
        
    def model_to_view(self, item=None):
        # Walls do not have names generate here a name and pass to view
        if item is None:
            self.view.clear()
        else:
            dct = item.to_dict()
            dct[labels.NAME] = self.name_for_item(item)
            self.view.from_dict(dct)
        
    def ask_position(self, index):
        callback = lambda position: self.set_position(position, index)
        self.point_clicker = PointClicker(self.mpl_controller)
        self.point_clicker.connect(self, self.point_clicker.EVENT_POINT_CLICKED,
                                   callback)
     
    def set_position(self, position, index):
        if len(self.model) == 0:
            self.new()
        self.model.selected_item.set_vertice(index, position)

           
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
    




        
        
