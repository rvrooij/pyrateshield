import os
import numpy as np
from pyrateshield.gui.main_view import MainView, TOOLBOX_LAYOUT
from pyrateshield.model import Model
from PyQt5.QtWidgets import QApplication, QMessageBox
from pyrateshield.gui.mpl_controller import MplController
from pyrateshield.gui.context_menu import ContextMenuController
from pyrateshield.gui.critical_point_controller import CriticalPointReportController
from pyrateshield.floorplan_and_dosemap import Floorplan, Geometry
from pyrateshield.gui.controllers import (#EditOriginController, 
                                          EditPixelSizeController, 
                                          EditFloorplanController,                                        
                                          NewProjectController,
                                          LoadSaveHelper)
                                          
from pyrateshield.gui.item_controllers import (EditSourceXrayController, 
                                               EditSourceCTController, 
                                               EditWallsController, 
                                               EditCriticalPointsController, 
                                               EditSourcesNMController, 
                                               EditShieldingController)
                                               
                                               
                                              

from pyrateshield import labels


    
class MainController():
    _critical_points_controller = None
    def __init__(self, dosemapper=None, model=None, view=None):
        
        if model is None:
            model = Model()
    
            
        if view is None:
            view = MainView()
        
        self.dosemapper = dosemapper
        
        self.view = view
        
        
        if model is None:
            model = self.get_empty_model()
        
        self._model = model
        
        self.controllers = self.create_controllers()
        
        self.set_callbacks()
        
        # display model
        #self.controllers[labels.CANVAS].plot_floorplan()
        
        
        self.context_menu_controller = ContextMenuController(view=self.view,
                             mpl_controller=self.controllers[labels.CANVAS],
                             model=model,
                             main_controller=self)
        
        self.load_model()
        
        self.controllers[labels.SHIELDINGS].view.setEnabled(True)
        
    @property
    def mpl_controller(self):
        return self.controllers[labels.CANVAS]
        
    @property
    def model(self):
        if self._model is None:
            self._model = Model()
        return self._model
    
    @model.setter
    def model(self, model):
        if model is self.model:
            return
        self._model = model
        self.load_model()
        
    def load_model(self):     
        for key, controller in self.controllers.items():
            controller.model = self.model

        #self.controllers[labels.CANVAS].plot_floorplan()

        self.context_menu_controller.model = self.model

        #event = self.model.floorplan.EVENT_UPDATE_GEOMETRY
        #self.model.floorplan.connect(self, event, self.refresh)
        
        # event = self.model.floorplan.EVENT_UPDATE_IMAGE
        # self.model.floorplan.connect(self, event, self.refresh)
        
        # event = self.model.EVENT_UPDATE_FLOORPLAN
        # self.model.connect(self, event, self.new_floorplan)

        # self.model.connect(self, self.model.EVENT_SELECT_ITEM, 
        #                    self.set_selected_item)
        

        # self.refresh()

    
    @property
    def controller_types(self):
        return {labels.CANVAS:                      MplController,
                labels.SOURCES_CT:                  EditSourceCTController,
                labels.SOURCES_XRAY:                EditSourceXrayController,
                labels.SOURCES_NM:                  EditSourcesNMController,
                labels.WALLS:                       EditWallsController,
                labels.SHIELDINGS:                  EditShieldingController,
                labels.CRITICAL_POINTS:             EditCriticalPointsController,
                #labels.FLOORPLAN:                   EditFloorplanController,
                labels.PIXEL_SIZE_CM:               EditPixelSizeController,
                # labels.ORIGIN_CM:                   EditOriginController,
                
                #labels.PREFERENCES:                 PreferenceController,
                
                labels.CRITICAL_POINT_REPORT_VIEW:  CriticalPointReportController}
                #labels.NEW_PROJECT:                 NewProjectController}

    
        
    def create_controllers(self):
        controllers = {}
        
        # shieldings = self.model.shieldings
        # walls = self.model.walls
        mpl_controller_type = self.controller_types[labels.CANVAS]
        
        mpl_controller = mpl_controller_type(dosemapper=self.dosemapper,
                                             view=self.view.views[labels.CANVAS],
                                             model=self.model)
        
        
        for key, contr_type in self.controller_types.items():
            view = self.view.views[key]
            
            if key == labels.CANVAS:
                controllers[labels.CANVAS] = mpl_controller
            
            elif key in (labels.SOURCES_NM, labels.SOURCES_CT, 
                       labels.SOURCES_XRAY, labels.WALLS, 
                       labels.CRITICAL_POINTS, 
                       labels.PIXEL_SIZE_CM, labels.SHIELDINGS):

                controllers[key] = contr_type(model=self.model, 
                                              view = view,
                                              mpl_controller=mpl_controller)
            
            
            elif key in (labels.CRITICAL_POINT_REPORT_VIEW):
                controllers[key] = contr_type(model=self.model, 
                                              view = view,
                                              dosemapper=self.dosemapper)
                
            elif key in (labels.NEW_PROJECT, labels.LOAD_SAVE, labels.FLOORPLAN):
                controllers[key] = contr_type(model=self.model,
                                              view=view,
                                              main_controller=self)
           
                
            else:
                raise KeyError()
                

        
        return controllers


        
        
    def set_callbacks(self):

        
        
        for label, tab in self.view.toolbox_tabs.items():
            
            if len(TOOLBOX_LAYOUT[label]) > 1:                
                callback = lambda index, label=label: self.tab_selected(index, label)
                tab.currentChanged.connect(callback)
                
            
        self.view.toolbox.currentChanged.connect(self.toolbox_selected)

        
        # {develop}
        mouse = self.controllers[labels.CANVAS].mouse
        mouse.connect(self, mouse.MOVE_EVENT, self.view.set_status_text)
        
        toolbar = self.view.views[labels.CANVAS].toolbar
        toolbar.connect(self, toolbar.EVENT_TOOLBUTTON_CLICK, self.toolbar_callback)
        
        
        
    
    def toolbar_callback(self, event_data):
        toolname, checked = event_data
        
        if toolname == 'side_panel':
            self.view.toolbox.setVisible(checked)
        elif toolname == 'save_project_as':
            self.save_as()
        elif toolname == 'load_project':
            self.load()
        elif toolname == 'save_project':
            self.save()
        elif toolname == 'load_image':
            self.load_image()
        elif toolname == 'new':
            self.new()
            
            
        
        
    def new_floorplan(self, floorplan):
        model = Model(floorplan=floorplan)
        self.model = model
        
        
    # def refresh(self, _=None):

    #     self.mpl_controller.refresh()
    #     tooltext = self.view.toolbox.itemText(self.view.toolbox.currentIndex())
        
    #     if tooltext == labels.FLOORPLAN:
    #         tab = self.view.toolbox_tabs[labels.FLOORPLAN]
    #         tabtext = tab.tabText(tab.currentIndex())
    #         if tabtext == labels.PIXEL_SIZE_CM:
    #             self.mpl_controller.pixel_size.set_visible(True)
    #         # elif tabtext == labels.ORIGIN_CM:
    #         #     self.mpl_controller.origin.set_visible(True)
                
    #     if self.model.floorplan.geometry.locked:
    #         self.view.set_tab_enabled(labels.PIXEL_SIZE_CM, True)
    #         #self.view.set_tab_enabled(labels.ORIGIN_CM, False)
            
    #     else:
    #         self.view.set_tab_enabled(labels.PIXEL_SIZE_CM, True)      
    #         #self.view.set_tab_enabled(labels.ORIGIN_CM, True)
            
    #     if self.model.filename is None:
    #         self.mpl_controller.view.toolbar.button_enabled('save_project', False)
    #     else:
    #         self.mpl_controller.view.toolbar.button_enabled('save_project', True)
        
        
    def toolbox_selected(self, label, index):
        if label == labels.PIXEL_SIZE_CM:            
            self.controllers[labels.PIXEL_SIZE_CM].update()
            
        tablabel = self.view.toolbox.itemText(label)
        index = self.view.toolbox_tabs[tablabel].currentIndex()
        self.tab_selected(tablabel, index)
        
    def tab_selected(self, index, label):
        text = self.view.toolbox_tabs[label].tabText(index)
        
        if text in [labels.SHIELDINGS]:
            wall = self.controllers[labels.WALLS].get_item_in_view()
            if wall is not None:
                shielding = self.model.shieldings.get_shielding_by_name(wall.shielding)
                self.controllers[text].model_to_view(shielding)

        
        # if text == labels.PIXEL_SIZE_CM:
            
            
        #     self.controllers[labels.PIXEL_SIZE_CM].update()
           
            
        
        
    def set_selected_item(self, item):
        # set edit menu to focus when an item is picked in the plot
        
        if item is not None:
            self.view.set_focus(item.label)
            self.controllers[item.label].refresh()
            
    def load_image(self):
       image = LoadSaveHelper.safe_load_image()
       if image is not None:
           # Load floorplan and reset pixel size (geometry)
           self.model.floorplan = Floorplan(image=image,
                                            geometry=Geometry())
           
           self.controllers[labels.PIXEL_SIZE_CM].update()
           
    def new(self):        
        model = LoadSaveHelper.safe_new_project()
        if model is not None:
            self.model = model
            
    def save(self):
        LoadSaveHelper.safe_write_model(model=self.model, 
                                        filename=self.model.filename)
            
    def save_as(self):
        LoadSaveHelper.safe_write_model(model=self.model)
               
    def load(self):
        model = LoadSaveHelper.safe_load_model(self.model.filename)
        
        if model is not None:        
            print('Setting Model')
            self.model = model
        else:
            print('No Model Selected!')
            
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
                                    
        
        return Model(floorplan=floorplan_model)
        
        
        
        
            
    
   

       
def main(model=None, controller=None, dm=None):
        app = QApplication([])
        
        controller = MainController(model=model, dosemapper=dm)
        window = controller.view
        window.show()    
        app.exec_()
    
if __name__ == "__main__":  
    from pyrateshield.dosemapper import Dosemapper

    project = '../../example_projects/Lu-177.psp'
    project = '../../example_projects/SmallProject/test4.zip'
    #project = '../../example_projects/LargeProject/project2.psp'
    model = Model.load_from_project_file(project)
    
    app = QApplication([])
    
    #with Dosemapper() as dm:
    controller = MainController(model=model, dosemapper=None)
    window = controller.view
    window.show()    
    app.exec_()
        

