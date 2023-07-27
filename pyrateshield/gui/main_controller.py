import numpy as np
import yaml
from pyrateshield.gui.main_view import MainView, TOOLBOX_LAYOUT
from pyrateshield.model import Model
from PyQt5 import QtGui
from PyQt5.QtWidgets import QApplication
#from pyrateshield.gui.mpl_controller import MplController

from pyrateshield.gui.graphics_items import  PixelItem, Marker
from pyrateshield.gui.toolbar import ToolbarController
from pyrateshield.dosemapper import Dosemapper
from pyrateshield.model_items import Wall, Material, ModelItem
from pyrateshield.gui.context_menu import ContextMenuController
from pyrateshield.gui.critical_point_controller import CriticalPointReportController
from pyrateshield.floorplan_and_dosemap import Floorplan, Geometry
from pyrateshield.gui import io, calculator, dosemap_style, isotopes
from pyrateshield.gui.toolbar import Toolbar
from pyrateshield.gui.item_controllers import (EditModelItemsController, 
                                               EditSourcesNMController,
                                               EditWallsController, 
                                               EditWallsController, 
                                               EditClearancesController, 
                                               EditShieldingsController,
                                               EditPixelSizeController,
                                               EditMaterialsController,
                                               EditMaterialsController)
                                                                                              
from pyrateshield import labels
import inspect

class MainController():
    _mpl_controller = None
    _critical_points_controller = None
    _calculator = None
    _dosemap_style = None
    model = None
    def __init__(self, dosemapper=None, model=None, view=None):
        
        if dosemapper is None:
            dosemapper = Dosemapper(multi_cpu=False)
        
        if model is None:
            model = self.get_empty_model()
    
     
            
        if view is None:
            view = MainView()
        
        self.dosemapper = dosemapper
        self.view = view
        self.model=model
        
    
        self.controllers = self.create_controllers()

        self.connect_model()
        
        self.set_view_callbacks()

        self.controllers[labels.SHIELDINGS].view.setEnabled(True)
        
    def graphics(self):
        return self.view.views[labels.CANVAS]
        
    def disconnect_model(self):
        for key, controller in self.controllers.items():           
            controller.disconnect_model()
            
        self.graphics().disconnect_model()
        
    def set_model(self, model):                   
        self.disconnect_model()
        self.model = model
        self.connect_model()
        
    def connect_model(self):           
        self.graphics().setModel(self.model)
        
        for key, controller in self.controllers.items():
            model = self.model.get_attr_from_label(key)
            controller.set_model(model)
   
        
        self.context_menu_controller.set_model(self.model)
        self.crit_point_controller.set_model(self.model)
        
    def itemChanged(self, *args, **kwargs):
        pass
   

    def set_view_callbacks(self):
        for label, tab in self.view.toolbox_tabs.items():            
            if len(TOOLBOX_LAYOUT[label]) > 1:                
                tab.currentChanged.connect(self.tab_selected)
                
        self.view.toolbox.currentChanged.connect(self.toolbox_selected)
       
       
        self.view.toolbar.buttonClick.connect(self.toolbar_callback)
        
        self.graphics().scene().selectionChanged.connect(self.graphics_selection_changed)
        
        
    def graphics_selection_changed(self):
        selected_items = self.graphics().scene().selectedItems()
        if len(selected_items) == 1:
            last_selected = selected_items[-1] 
            self.select_item(last_selected)

    def select_item(self, item):
        if isinstance(item, Marker):
            item = item.parent_line
            
        if isinstance(item, PixelItem):
            item = item.model

        if isinstance(item, Wall):
            self.view.set_focus(labels.WALLS)                            
            self.controllers[labels.WALLS].item_to_view(item)
            
        elif isinstance(item, ModelItem):        
            self.view.set_focus(item.label)
            self.controllers[item.label].item_to_view(item)            
        

      
    @property
    def controller_types(self):
        return {
                labels.SOURCES_CT:        EditModelItemsController,
                labels.SOURCES_XRAY:      EditModelItemsController,
                labels.SOURCES_NM:        EditSourcesNMController,
                labels.CLEARANCE:         EditClearancesController,
                labels.WALLS:             EditWallsController,
                labels.SHIELDINGS:        EditShieldingsController,
                labels.CRITICAL_POINTS:   EditModelItemsController,
                labels.PIXEL_SIZE_CM:     EditPixelSizeController,
                labels.MATERIALS:         EditMaterialsController}       

        
    def create_controllers(self):
        # FIX!: dosemapper=self.dosemapper,
        
        view = self.view.views[labels.CANVAS]
        
    
        
        self.toolbar_controller = ToolbarController(view=self.view.toolbar,
                                                    model=self.model,
                                                    parent=self)
                                                  
        
        self.context_menu_controller = ContextMenuController( 
            model=self.model, view=self.graphics(), parent=self)
        
        view = self.view.views[labels.CRITICAL_POINT_REPORT_VIEW]
        self.crit_point_controller = CriticalPointReportController(
            view=view, model=self.model, 
            controller=self, dosemapper=self.dosemapper)
        
    
        controllers = {}
        for key in self.controller_types.keys():
                    # labels.CRITICAL_POINTS, labels.PIXEL_SIZE_CM, 
                    #  labels.MATERIALS):
           
            contr_type = self.controller_types[key]
            view = self.view.views[key]
            model = self.model.get_attr_from_label(key)
            controllers[key] = contr_type(model = model, 
                                          view = view,
                                          parent = self)
            
        
                                         
        return controllers

            
    def toolbox_selected(self, _=None):
        self.tab_selected()
        
        
    def tab_selected(self, index=None):        
        label = self.view.get_active_tool_panel_name()
        self.view.focusSet.emit(label)
        
    def toolbar_callback(self, toolname):

        if toolname == Toolbar.SAVE_AS:
            self.save_as()
        elif toolname == Toolbar.LOAD:
            self.load()
        elif toolname == Toolbar.SAVE:
            self.save()
        elif toolname == Toolbar.IMAGE:
            self.load_image()
        elif toolname == Toolbar.NEW:
            self.new()
        elif toolname == Toolbar.CALCULATOR:
            self.show_calculator()
        elif toolname == Toolbar.DOSEMAP_STYLE:
            self.show_dosemap_style()
        elif toolname == Toolbar.SNAPSHOT:
            self.snapshot()
        elif toolname == Toolbar.ISOTOPES:
            self.show_isotopes()
           
    def snapshot(self):
        file = io.ask_new_image_file('Save snapshot to disk')
        if file is not None:
          
            
            viewport = self.view.views[labels.CANVAS].viewport()
            pixmap = QtGui.QPixmap(viewport.size())
            painter = QtGui.QPainter(pixmap)
            viewport.render(painter)
            painter.end()
            
            pixmap.save(file)
            
            
    def load_image(self):
       image = io.safe_load_image()
       if image is not None:
           
           # Load floorplan and reset pixel size (geometry)
           self.model.floorplan.image = image                                                    
           self.view.set_focus(labels.PIXEL_SIZE_CM)
           
    def new(self):        
        confirm = io.confirm_new_project()
        if confirm:
            self.set_model(self.get_empty_model())
        self.view.set_focus(labels.SOURCES_NM)
        
            
    def save(self):
        io.safe_write_model(model=self.model, 
                                        filename=self.model.filename)
            
    def save_as(self):
        io.safe_write_model(model=self.model)
               
    def load(self):
        model = io.safe_load_model(self.model.filename)        
        if model is not None:         
            self.set_model(model)
               
    def show_calculator(self):
        self._calculator = calculator.Controller()
        self._calculator.view.show()
    
    def show_dosemap_style(self):
        self._dosemap_style = dosemap_style.Controller(self.model)
        self._dosemap_style.view.show() 
        
    def show_isotopes(self):
        self._isotopes = isotopes.Controller()
        self._isotopes.view.show()
        self._isotopes.view.resize(500, 300)
        
        
    def get_empty_model(self):
        default_empty_size_y = 1E2 # empty canvas number of pixels in y
        default_empty_size_cm = (1E4, 1E4) # default new size in cm
        
        shape_cm = (default_empty_size_cm)
        
        
        pixel_size = shape_cm[1] / default_empty_size_y
        
              
        # rounds pixels in x down, should not matter for large arrays
        shape_pixels = (int(shape_cm[0] / pixel_size), 
                        int(shape_cm[1] / pixel_size), 3)

        empty_canvas = np.ones(shape_pixels)
        
        geometry = Geometry(pixel_size_cm=pixel_size,
                            locked=True)
    
        floorplan_model = Floorplan(image=empty_canvas, geometry=geometry)
                                    
        
        materials = yaml.safe_load(
            """
            - Attenuation Table: None
              Buildup Table: None
              Density: 1
              Name: None
              Radtracer Material: None
            - Attenuation Table: Water
              Buildup Table: Water
              Density: 0.998
              Name: Water
              Radtracer Material: Water
            - Attenuation Table: Lead
              Buildup Table: Lead
              Density: 11.35
              Name: Lead
              Radtracer Material: Lead
            - Attenuation Table: Concrete
              Buildup Table: Concrete
              Density: 2.3
              Name: Concrete
              Radtracer Material: Concrete
            - Attenuation Table: Concrete-Barite
              Buildup Table: Concrete
              Density: 3.35
              Name: Concrete-Barite
              Radtracer Material: Concrete-Barite
            - Attenuation Table: Brick
              Buildup Table: Concrete
              Density: 1
              Name: Brick
              Radtracer Material: Concrete
            """)
        
        materials = [Material.from_dict(item) for item in materials]
        
        return Model(floorplan=floorplan_model, materials=materials)
        

       
def main(model=None, controller=None, dm=None):
        app = QApplication([])
        
        controller = MainController(model=model, dosemapper=dm)
        window = controller.view
        window.show()    
        app.exec_()
    


    
        
if __name__ == "__main__":  
    project = '../../example_projects/SmallProject/project.zip'
    
    # project = '../../example_projects/LargeProject/project.zip'
    
    model = Model.load_from_project_file(project)
    
    app = QApplication([])
    dosemapper = Dosemapper(multi_cpu=True)
    #controller = MainController(model=Model(), dosemapper=None)
    controller = MainController(model=model, dosemapper=dosemapper)

    window = controller.view
    window.show()    
    app.exec_()
