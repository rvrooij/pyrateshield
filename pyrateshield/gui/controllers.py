from PyQt5.QtWidgets  import QFileDialog, QErrorMessage
from pyrateshield import labels, Observable, GLOBAL_LOG_LEVEL
from pyrateshield.floorplan_and_dosemap import Floorplan, Geometry, MeasuredGeometry
from pyrateshield.model_items import Constants
from pyrateshield.model import Model
from pyrateshield.gui.mpl_view import MovePointByMouse, PointClicker
from pyrateshield import Logger
import numpy as np
import math
import os
import copy

CONSTANTS = Constants()

LOG_LEVEL = GLOBAL_LOG_LEVEL
LOG_LEVEL = 10

class LoadSaveHelper:
    
    
    @staticmethod
    def safe_load_model(filename=None):
        # filename only used to extract current folder
        
        newfile = LoadSaveHelper.select_project_file(filename,
                                                      must_exist=True)
    
        if filename is not None:
            try:
                model = Model.load_from_project_file(newfile)
            except IOError:
                error_dialog = QErrorMessage()
                error_dialog.showMessage(f'Could not read from {filename}!')
                model = None
                raise
        else:
            raise
            
        return model
    
    @staticmethod
    def safe_write_model(model=None, filename=None):
        if filename is None:
            filename = LoadSaveHelper.select_project_file(model.filename)
            
        if filename is not None:
            try:
                model.save_to_project_file(filename)
                model.filename = filename
            except:
                error_dialog = QErrorMessage()
                error_dialog.showMessage(f'Could not write to {filename}!')
                raise
        
        
    @staticmethod
    def safe_load_image(filename=None):
        if filename is None:
            filename = LoadSaveHelper.ask_image_file()
        return filename
            
            
    
    @staticmethod        
    def ask_image_file(title):
        extensions = "Image Files (*.png *.jpg *.jpeg *.tiff *.bmp)"
        file = LoadSaveHelper.ask_existing_file(title, extensions)
        if file == '':
            file = None
    
    @staticmethod
    def ask_existing_file(title, extensions, directory=None):
        filedialog = QFileDialog(directory=directory)
        filedialog.setFileMode(QFileDialog.ExistingFile)
        file = str(QFileDialog.getOpenFileName(filedialog, title, "",
                                               extensions)[0])
        if file == '': # Cancel
            file = None
        return file
    @staticmethod    
    def ask_new_file(title, extensions, directory=None):
        filedialog = QFileDialog(directory=directory)
        filedialog.setFileMode(QFileDialog.AnyFile)
        file = str(QFileDialog.getSaveFileName(filedialog, title, "",
                                               extensions)[0])
        
        if file == '': # Cancel
            file = None
        
        return file

    @staticmethod            
    def select_project_file(filename=None, must_exist=False):
        # filename only used for finding current folder
        
        if filename is not None:
            folder = os.path.split(filename)[0]
            if not os.path.exists(folder):
                folder = None
        else:
            folder = None
            
        if must_exist:
            file_selector = LoadSaveHelper.ask_existing_file
        else:
            file_selector = LoadSaveHelper.ask_new_file
            
            
        project_file = file_selector("Select Project File", 
                                     "PyrateShield Projects (*.zip *.psp)",
                                     directory=folder)
        
        return project_file
        
       
  
        
    
class ModelUpdateController:
    _model = None
    
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        if model is self.model:
            return
        
        if isinstance(self.model, Observable):
            self.model.disconnect(self)

        self._model = model
        
        self.connect_model()
        
    def model_to_view(self, item=None):
        pass
    
    def connect_model(self):
        pass
    

        
            
    
class NewProjectController(ModelUpdateController):
    _default_empty_size_y = 1E2 # empty canvas number of pixels in y
    _default_empty_size_cm = (1E4, 1E4) # default new size in cm
    
    _image_file = None
    _keep_geometry = None
    
    def __init__(self, view=None, model=None, main_controller=None):
        ModelUpdateController.__init__(self)
        self.view = view
        self.model = model
        self.main_controller = main_controller
        
        self.view.confirm_button.clicked.connect(self.confirm)
        self.view.image_button.clicked.connect(self.select_image)  
        self.model_to_view()

    def select_image(self):
        file = self.ask_image_file("Select bitmap image")
        
        if isinstance(file, str) and file != '' and os.path.exists(file):
            self.view.image_label.setText(file)
            self.load_image()
        
    def model_to_view(self, _=None):
        self.view.x.setValue(self._default_empty_size_cm[0])
        self.view.y.setValue(self._default_empty_size_cm[1])
        
    def load_image(self):
        file = self.view.image_label.text()
        
        if isinstance(file, str) and file != '' and os.path.exists(file):
            model = Model()
            model.floorplan.load_image_from_file(file)
            model.match_extent_to_floorplan()
            self.main_controller.model = model
            self.main_controller.view.set_focus(labels.PIXEL_SIZE_CM)

    def load_empty(self):
        
       
        shape_cm = (int(self.view.x.value()), int(self.view.y.value()))
        
        
        pixel_size = shape_cm[1] / self._default_empty_size_y
        
        
        
        origin = (0, 0)
        
        
        # rounds pixels in x down, should not matter for large arrays
        shape_pixels = (int(shape_cm[0] / pixel_size), 
                        int(shape_cm[1] / pixel_size))


        empty_canvas = np.ones(shape_pixels)
        
        geometry = Geometry(origin_cm=origin, 
                            pixel_size_cm=pixel_size,
                            locked=True)
    
        floorplan_model = Floorplan(image=empty_canvas, geometry=geometry)
                                    
        
        model = Model(floorplan=floorplan_model)
  
        
        self.main_controller.model = model
        
    def confirm(self):
     
        if self.view.choose_image.isChecked():
            self.load_image()
        elif self.view.choose_empty.isChecked():
            self.load_empty()
        
    
          
class EditFloorplanController(ModelUpdateController):
    def __init__(self, view=None, model=None, main_controller=None):
        ModelUpdateController.__init__(self)
        
        self.model = model
        self.view = view
        self.main_controller = main_controller
        self.view.image_button.clicked.connect(self.select_image)  
        self.model_to_view()
    
    def connect_model(self):
        self.refresh()
        
    def refresh(self):
        self.model_to_view()
    
    def model_to_view(self, _=None):
        pass

    def select_image(self):
        file = self.ask_image_file("Select bitmap image")
        if isinstance(file, str) and file != '' and os.path.exists(file):
            self.view.image_label.setText(file)
            self.load_image()
            self.main_controller.view.set_focus(labels.PIXEL_SIZE_CM)

    def load_image(self):
        file = self.view.image_label.text()
        
        if isinstance(file, str) and file != '' and os.path.exists(file):
            self.model.floorplan.load_image_from_file(file)
            
            if not self.view.keep_geometry.isChecked():
                self.model.geometry = Geometry()
            
            
                         
    def ask_image_file(self, title):
        extensions = "Image Files (*.png *.jpg *.jpeg *.tiff *.bmp)"
        return LoadSaveHelper.ask_existing_file(title, extensions)


# class EditOriginController(ModelUpdateController):

#     def __init__(self, view=None, model=None, mpl_controller=None):
#         ModelUpdateController.__init__(self)
#         self.view = view
#         self.model = model
#         self.mpl_controller = mpl_controller

        
        
#         self.view.measure_button.clicked.connect(self.measure)
        
        
#         self.view.confirm_fixed.clicked.connect(lambda _: self.confirm_fixed())
#         self.view.confirm_moving.clicked.connect(lambda _: self.confirm_moving())
        
#     def connect_model(self):
#         pass
#         # self.model.connect(self, self.model.floorplan.EVENT_UPDATE_GEOMETRY, 
#         #                    self.model_to_view)
        
#         self.refresh()
    
#     def refresh(self):
#         self.model_to_view()
        
#     def get_new_origin(self):
#         return (self.view.get_position()[0],
#                 self.view.get_position()[1])
     
#     def model_to_view(self):
#         self.view.set_position(self.model.floorplan.geometry.origin_cm)
        
#     def measure(self):
#         self.point_clicker = PointClicker(self.mpl_controller)
#         # self.point_clicker.connect(self, self.point_clicker.EVENT_POINT_CLICKED,
#         #                            self.set_position)

        
#     def set_position(self, position):
#         origin = self.model.floorplan.geometry.origin_cm
        
#         new_origin = [origin[0] + position[0],
#                       origin[1] + position[1]]
        
#         self.view.set_position(new_origin)
        
#         dx = new_origin[0]  - origin[0]
#         dy = new_origin[1]  - origin[1]
        

#         self.mpl_controller.origin.mpl_item.set_xdata(dx)
#         self.mpl_controller.origin.mpl_item.set_ydata(dy)
#         self.mpl_controller.draw()


#     def confirm_fixed(self, origin_cm=None):
#         if origin_cm is None:
#             origin_cm = self.model.floorplan.geometry.origin_cm

#         new_origin = self.get_new_origin()
        
#         shiftx = origin_cm[0] - new_origin[0] 
#         shifty = origin_cm[1] - new_origin[1] 
        
#         self.model.shift_cm(shiftx, shifty)
            
#         self.model.floorplan.geometry.origin_cm = new_origin
#         self.mpl_controller.origin.set_visible(True)
        
    
#     def confirm_moving(self):
#         new_origin = self.view.get_position()
#         self.model.floorplan.geometry.origin_cm = new_origin
#         self.mpl_controller.origin.set_visible(True)
      
        
class EditPixelSizeController(Logger):
    _geometry = None
    pixel_distance = None
    
    def __init__(self, view=None, model=None, mpl_controller=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        
        self.view = view
        self.model = model
        self.mpl_controller = mpl_controller
        self.view.measure_button.clicked.connect(self.measure)
        
        self.view.connect(self, self.view.EVENT_GEOMETRY_RADIO_BUTTON,
                          self.switch_geometry)
        
        self.view.confirm_button.clicked.connect(self.confirm)
        
        self.refresh()
        
    @property
    def pixel_size_cm(self):
        if self.view.choose_fixed.isChecked():
            return float(self.view.pixel_size.text())
        else:
            return self.distance_cm / self.distance_pixels
        
    @pixel_size_cm.setter
    def pixel_size_cm(self, value):
        self.view.pixel_size.setText(str(value))
        
    @property
    def distance_cm(self):
        return float(self.view.physical_distance.text())
    
    @distance_cm.setter
    def distance_cm(self, value):
        self.view.physical_distance.setText(float(value))
        
    @property
    def pixel_distance(self):
        return float(self.view.pixel_distance.text())
    
    @pixel_distance.setter
    def pixel_distance(self, value):
        self.view.pixel_distance.setText(str(value))
        

    def refresh(self):
        # create copy so change are not directly picked up by gui
        # changes are send to gui after confirm button click
        geometry = self.model.floorplan.geometry
        if isinstance(self.model.floorplan.geometry, MeasuredGeometry):
            self.distance_cm = geometry.distance_cm
            vvp = geometry.vertices_pixels
            distance_pixels = np.linalg.norm(vvp)
            self.distance_pixels 
            
            
        else:
            self.fixed_geometry = copy.copy(self.model.floorplan.geometry)
            self.measured_geometry = self.model.floorplan.geometry.to_measured()
            self.model_to_view(self.fixed_geometry)
            
        
    def switch_geometry(self, event_data):
        fixed = event_data[labels.LOCKED]
        print(event_data)
        if fixed:
            self.model_to_view(self.fixed_geometry)
        else:
            self.model_to_view(self.measured_geometry)
        
            
    def update_line(self):
        mpl_item = self.mpl_controller.mpl_items.pixel_size
        mpl_item.model_item.vertices = self.measured_geometry.vertices
        self.mpl_controller.draw()
        
   
    def measure(self, _=None):
        clicker = PointClicker(mpl_controller=self.mpl_controller)
        def draw_geometry_line(position):
            clicker.disconnect(self)
            vertices = [position, position]
            mpl_item = self.mpl_controller.mpl_items.pixel_size  
            self.logger.debug(f'Postion {position}')
            mpl_item.model_item.vertices = vertices
            
            
        
            mover = MovePointByMouse(mouse=self.mpl_controller.mouse, 
                                     model_item=mpl_item.model_item,
                                     vertex_index=1, hold=False)
            
            def finished(_=None):               
                self.view_to_model() 
                #self.model_to_view(self.measured_geometry)
        
            mover.connect(self, mover.EVENT_FINISHED, finished)
            # X = mpl_item.get_xdata()
            # Y = mpl_item.get_ydata()
            # vv = [X[0], Y[0], X[1], Y[1]]
            # vvp = [self.measured_geometry.cm_to_pixels(vi) for vi in vv]
            
            
        
       
        clicker.connect(self, clicker.EVENT_POINT_CLICKED, draw_geometry_line)
        return
        

    def confirm(self):
        success = self.view_to_model()
        
        if not success:
            return
        
        if self.view.choose_fixed.isChecked():
            self.model.floorplan.geometry = self.fixed_geometry
        else:
            
            
            
            
            self.logger.debug(f'vv: {vv}')
            
        
            
            
            self.model.floorplan.geoemetry = self.measured_geometry
            
        
        self.refresh()
        
    def view_to_model(self):
    
   
      if self.view.choose_fixed.isChecked(): 
          self.logger.debug('Update Fixed Geometry!')
          try:
              pixel_size_cm = float(self.view.pixel_size.text())
          except:
              return False
         
          if pixel_size_cm <= 0:
              return False
          self.fixed_geometry.pixel_size_cm = pixel_size_cm
                           
      elif self.view.choose_measured.isChecked(): 
         self.logger.debug('Update Measured Geometry!')
         try:
             distance_cm = float(self.view.physical_distance.text())
         except:
             return False
         
         vv = self.mpl_controller.mpl_items.pixel_size.model_item.vertices
         vvp = [self.measured_geometry.cm_to_pixels(vi) for vi in vv]
         
         
         self.logger.debug(f'Setting vertices in pixels to {vvp}')
         self.measured_geometry.vertices_pixels = vvp
         
         self.measured_geometry.distance_cm = distance_cm
          
         
     
      return True
        
    def model_to_view(self, geometry):
        if isinstance(geometry, MeasuredGeometry):
            distance_cm = geometry.distance_cm
            pixel_distance = geometry.distance_pixels
            pixel_size_cm = geometry.pixel_size_cm
            
            self.view.physical_distance.setText(str(round(distance_cm)))
            self.view.pixel_distance.setText(str(round(pixel_distance)))
            self.view.pixel_size_measured.setText(str(round(pixel_size_cm, 3)))
            self.view.physical_distance.setText(str(distance_cm))
            self.view.set_choose_measured()
            self.view.pixel_size.setText('')
            self.update_line()         
        else:
            self.view.choose_measured.setChecked(False)
            self.view.choose_fixed.setChecked(True)
            self.view.pixel_size.setText(str(geometry.pixel_size_cm))
            self.view.set_choose_fixed()
            
            self.view.physical_distance.setText('')
            self.view.pixel_size_measured.setText('')
            self.view.pixel_distance.setText('')
    
        
        
        
        
        
        
        
        
        
        
    
        
    # def connect_model(self):
    #     # self.model.floorplan.connect(self, 
    #     #                              self.model.floorplan.EVENT_UPDATE_GEOMETRY,
    #     #                              self.connect_geometry)
        
    #     # self.geometry.connect(self, self.EVENT_UPDATE_ITEM, self.update_by_model)
        
    #     self.refresh()
    
    # def connect_geometry(self, event_data):
    #     pass
    #     # if label == labels.GEOMETRY:
    #     #     floorplan, old_geometry, geometry = event_data
    #     #     old_geometry.disconnect(self)
    #     #     self.geometry.connect(self, self.EVENT_UPDATE_ITEM, self.update_by_model)
    #     #     self.refresh()
        
    # # def reset(self):
    # #     self.geometry = copy(model.foorplan.geometry)
    # #     self.refresh()
    
    # @property
    # def mpl_pixel_size(self):
    #     return self.mpl_controller.mpl_items.pixel_size    
        
    #     #self.view.connect(self, self.view.EVENT_VIEW_UPDATE, self.update_by_view)
        
    #     self.view.confirm_button.clicked.connect(self.view_to_model)
        
    #     self.model_to_view()
        
    
        
   
        
    # def update_by_model(self, event_data):
    #     #model_item, label, old_value, new_value = event_data
    #     self.model_to_view()
        
    # def update_by_view(self, _=None):
    #     if self.view.choose_measured.isChecked():
    #         try:
    #             distance_cm = float(self.view.physical_distance.text())
    #             pixel_distance = float(self.view.pixel_distance.text())
    #         except:
                
    #             return
    #         if pixel_distance > 0:
    #             pixel_size_cm = distance_cm / pixel_distance
    #         else:
    #             return
            
    #         self.view.pixel_size_measured.setText(str(round(pixel_size_cm, 3)))
    #         self.view.pixel_size.setText('')
            
    
    # def refresh(self):
    #     self.model_to_view()
        
    # # def update_by_line(self, event_data=None):
    # #     vv, _ = event_data
    # #     distance_cm = math.sqrt((vv[0][0]-vv[1][0])**2\
    # #                             + (vv[0][1] - vv[1][1])**2)
            
        
    # #     vvp = [self.model.floorplan.geometry.cm_to_pixels(vv[0]),
    # #            self.model.floorplan.geometry.cm_to_pixels(vv[1])]
        
        
    # #     pixel_distance = math.sqrt((vvp[0][0]-vvp[1][0])**2\
    # #                              + (vvp[0][1] - vvp[1][1])**2)
            
    # #     self.view.pixel_distance.setText(str(round(pixel_distance)))
    # #     # triggers update pixel size
    # #     self.view.physical_distance.setText(str(round(distance_cm)))
                
    
            
    
    
    # # def calculate_new_origin(self, new_pixel_size_cm):
    # #     # If origin is (0, 0) no changes
    # #     origin_pixels = self.model_item.cm_to_pixels((0, 0))        
    # #     new_origin_cm = [oi * new_pixel_size_cm for oi in origin_pixels]
    # #     return new_origin_cm
    

    # # def move_model_for_new_origin(self, new_origin_cm):
    # #     # if only pixel_size changes the origin_cm will be displayed on a different
    # #     # location on the floorplan
    # #     # move all objects in model to keep origin in place
    # #     # as long as origin is (0, 0) nothing will happen
        
        
    # #     origin_cm = self.model.floorplan.geometry.origin_cm
    # #     dx = new_origin_cm[0] - origin_cm[0]
    # #     dy = new_origin_cm[1] - origin_cm[1]
        
     
        
    # #     self.model.shift_cm(dx, dy)
        
        

    
        

    # def measure(self, event_data):
    #     pass
    #     # if not isinstance(self.geoemetry, MeasuredGeometry):
    #     #     new_geometry = MeasuredGeometry(origin_cm=self.geometry.origin_cm,
    #     #                                     distance_cm=1,
                                            
        
    #     # def start_draw(self, position):
    #     #     pass
    #     #     new_geometry = MeasuredGeometry()
        
    #     # self.mouse.connect(self, self.mouse.EVENT_LEFT_CLICK, start_draw)
        
        
        
        
        
    #     # self.drawer = LineDrawer(self.mpl_controller, 
    #     #                          self.mpl_controller.pixel_size.mpl_item)
        
    #     # self.drawer.connect(self, self.drawer.EVENT_DRAW_FINISHED, 
    #     #                     self.update_by_line)
        





    




        
        
