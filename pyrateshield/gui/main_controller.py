from pyrateshield.gui.main_view import MainView
from pyrateshield.model import Model
from PyQt5.QtWidgets import QApplication
from pyrateshield.gui.mpl_controller import MplController

from pyrateshield.gui.context_menu import ContextMenuController
from pyrateshield.gui.critical_point_controller import CriticalPointReportController

from pyrateshield.gui.item_controllers import (EditOriginController, 
                                               EditPixelSizeController, 
                                               EditSourceXrayController, 
                                               EditSourceCTController, 
                                               EditWallsController, 
                                               EditCriticalPointsController, 
                                               EditSourcesNMController, 
                                               EditShieldingController,
                                               EditFloorplanController,
                                               LoadSaveController,
                                               PreferenceController)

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
            
        self._model = model
        
        self.controllers = self.create_controllers()
        
        self.set_callbacks()
        
        # display model
        self.controllers[labels.CANVAS].plot()
        
        
        self.context_menu_controller = ContextMenuController(view=self.view,
                                                             mpl_controller=self.controllers[labels.CANVAS],
                                                             model=model,
                                                             controller=self)
        
        self.load_model()
        
        
        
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
        self._model = model
        self.load_model()
        
    def load_model(self):
        self.model.match_extent_to_floorplan()
        
       
        
        for key, model in self.models.items():
            print('Key')
            controller = self.controllers[key]
            controller.model = model
            
        self.controllers[labels.WALLS].shieldings = self.model.shieldings
        self.controllers[labels.WALLS].model_to_view()
        
        self.controllers[labels.SHIELDINGS].walls = self.model.walls
        self.controllers[labels.SHIELDINGS].model_to_view()
        
        self.controllers[labels.CANVAS].plot()

        self.context_menu_controller.model = model
        
        event = self.model.floorplan.EVENT_UPDATE_GEOMETRY
        self.model.floorplan.connect(self, event, self.refresh)
        
        event = self.model.floorplan.EVENT_UPDATE_IMAGE
        self.model.floorplan.connect(self, event, self.refresh)
        
        event = self.model.EVENT_UPDATE_FLOORPLAN
        self.model.connect(self, event, self.new_floorplan)

    @property    
    def models(self):
        return {labels.SOURCES_CT:                  self.model.sources_ct,
                labels.SOURCES_XRAY:                self.model.sources_xray,
                labels.SOURCES_NM:                  self.model.sources_nm,
                labels.WALLS:                       self.model.walls,
                labels.SHIELDINGS:                  self.model.shieldings,
                labels.CRITICAL_POINTS:             self.model.critical_points,
                labels.FLOORPLAN:                   self.model,
                labels.PIXEL_SIZE_CM:               self.model.floorplan,
                labels.ORIGIN_CM:                   self.model,
                labels.LOAD_SAVE:                   self,
                labels.PREFERENCES:                 self.model,
                labels.CANVAS:                      self.model,
                labels.CRITICAL_POINT_REPORT_VIEW:  self.model}
          #      'mpl': self.model}
    
    @property
    def controller_types(self):
        return {labels.SOURCES_CT:                  EditSourceCTController,
                labels.SOURCES_XRAY:                EditSourceXrayController,
                labels.SOURCES_NM:                  EditSourcesNMController,
                labels.WALLS:                       EditWallsController,
                labels.SHIELDINGS:                  EditShieldingController,
                labels.CRITICAL_POINTS:             EditCriticalPointsController,
                labels.FLOORPLAN:                   EditFloorplanController,
                labels.PIXEL_SIZE_CM:               EditPixelSizeController,
                labels.ORIGIN_CM:                   EditOriginController,
                labels.LOAD_SAVE:                   LoadSaveController,
                labels.PREFERENCES:                 PreferenceController,
                labels.CANVAS:                      MplController,
                labels.CRITICAL_POINT_REPORT_VIEW:  CriticalPointReportController}

    
        
    def create_controllers(self):
        controllers = {}
        for key, model in self.models.items():
            controller_type = self.controller_types[key]
            view = self.view.views[key]
            controllers[key] = controller_type(model=model, view = view)
            
        controllers[labels.WALLS].shieldings = self.model.shieldings
        controllers[labels.SHIELDINGS].walls = self.model.walls

        mpl_controller = controllers[labels.CANVAS]
        mpl_controller.dosemapper = self.dosemapper
        
        for label in [labels.WALLS, labels.SOURCES_CT, labels.SOURCES_NM,
                      labels.SOURCES_XRAY, labels.ORIGIN_CM, 
                      labels.PIXEL_SIZE_CM, labels.CRITICAL_POINTS]:
        
            controllers[label].mpl_controller = mpl_controller
            
        
        
        return controllers


        
        
    def set_callbacks(self):
        self.model.connect(self, self.model.EVENT_SELECT_ITEM, self.set_selected_item)
        
        
        for label, tab in self.view.toolbox_tabs.items():
            callback = lambda index, label=label: self.tab_selected(index, label)
            tab.currentChanged.connect(callback)
            
            
        
        self.view.toolbox.currentChanged.connect(self.toolbox_selected)
        
        
        

        
       
        
        # {develop}
        mouse = self.controllers[labels.CANVAS].mouse
        mouse.connect(self, mouse.MOVE_EVENT, self.view.set_status_text)
        
    def new_floorplan(self, floorplan):
        
        print('New FloorPlan!!!')
        model = Model(floorplan=floorplan)
        self.model = model
        
        
    def refresh(self, _=None):
        self.mpl_controller.refresh()
        tooltext = self.view.toolbox.itemText(self.view.toolbox.currentIndex())
        
        if tooltext == labels.FLOORPLAN:
            tab = self.view.toolbox_tabs[labels.FLOORPLAN]
            tabtext = tab.tabText(tab.currentIndex())
            if tabtext == labels.PIXEL_SIZE_CM:
                self.mpl_controller.pixel_size.set_visible(True)
            elif tabtext == labels.ORIGIN_CM:
                self.mpl_controller.origin.set_visible(True)
            
            
        
    def toolbox_selected(self, index):
        text = self.view.toolbox.itemText(index)
        tab_index = self.view.toolbox_tabs[text].currentIndex()
        self.tab_selected(tab_index, text)           
        
      
                
        
        print('Toolbox selected: ', self.view.toolbox.itemText(index))
        
    def tab_selected(self, index, label):
        print('Tab selected', label, index)
        if label == labels.FLOORPLAN:
            text = self.view.toolbox_tabs[label].tabText(index)
            if text == labels.PIXEL_SIZE_CM:
                self.mpl_controller.pixel_size.set_visible(True)
                self.mpl_controller.origin.set_visible(False)
            elif text == labels.ORIGIN_CM:
                self.mpl_controller.pixel_size.set_visible(False)
                self.mpl_controller.origin.set_visible(True)
        else:
            self.mpl_controller.pixel_size.set_visible(False)
            self.mpl_controller.origin.set_visible(False)
                

    def set_selected_item(self, item):
        # set edit menu to focus when an item is picked in the plot
        self.view.set_focus(item.label)
        
        

        
def main(model=None, controller=None, dm=None):
        app = QApplication([])
        
        controller = MainController(model=model, dosemapper=dm)
        window = controller.view
        window.show()    
        app.exec_()
    
if __name__ == "__main__":  
    from pyrateshield.dosemapper import Dosemapper

    
    project = '/Users/marcel/git/pyrateshield/example_projects/SmallProject/project.psp'
    
    model = Model.load_from_project_file(project)
    
    app = QApplication([])
    
    with Dosemapper() as dm:
        controller = MainController(model=model, dosemapper=dm)
        window = controller.view
        window.show()    
        app.exec_()
   
        
