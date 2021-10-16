from pyrateshield.gui.main_view import MainView
from pyrateshield.model import Model
from PyQt5.QtWidgets import QApplication
from pyrateshield.gui.mpl_controller import MplController
from pyrateshield.model_items import MeasuredGeometry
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
                                               PreferenceController,
                                               NewProjectController)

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
        self.controllers[labels.CANVAS].plot_floorplan()
        
        
        self.context_menu_controller = ContextMenuController(view=self.view,
                             mpl_controller=self.controllers[labels.CANVAS],
                             model=model,
                             controller=self)
        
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
        self.model.match_extent_to_floorplan()
        
       
        for key, model in self.models.items():
            controller = self.controllers[key]
            controller.model = model
            
        self.controllers[labels.WALLS].shieldings = self.model.shieldings
        self.controllers[labels.WALLS].model_to_view()
        
        self.controllers[labels.SHIELDINGS].walls = self.model.walls
        self.controllers[labels.SHIELDINGS].model_to_view()
        
        self.controllers[labels.CANVAS].plot_floorplan()

        self.context_menu_controller.model = model
        
        

        event = self.model.floorplan.EVENT_UPDATE_GEOMETRY
        self.model.floorplan.connect(self, event, self.refresh)
        
        event = self.model.floorplan.EVENT_UPDATE_IMAGE
        self.model.floorplan.connect(self, event, self.refresh)
        
        event = self.model.EVENT_UPDATE_FLOORPLAN
        self.model.connect(self, event, self.new_floorplan)


        # below should force gui update
        for container in (self.model.sources_ct,
                          self.model.sources_xray,
                          self.model.sources_nm,
                          self.model.walls,
                          self.model.shieldings,
                          self.model.critical_points):
            
            if len(container) > 0:
                container.selected_item = container[0]


        self.model.connect(self, self.model.EVENT_SELECT_ITEM, 
                           self.set_selected_item)
        
        self.refresh()
       
            
        # event = self.model.floorplan.EVENT_UPDATE_GEOMETRY
        # self.model.floorplan.connect(self, event, self.floor_plan_changed)
        
        # event = self.model.floorplan.EVENT_UPDATE_IMAGE
        # self.model.floorplan.connect(self, event, self.floor_plan_changed)
        
        # event = self.model.EVENT_UPDATE_FLOORPLAN
        # self.model.connect(self, event, self.floor_plan_changed)
        
       
        

        
        
        

    @property    
    def models(self):
        return {labels.SOURCES_CT:                  self.model.sources_ct,
                labels.SOURCES_XRAY:                self.model.sources_xray,
                labels.SOURCES_NM:                  self.model.sources_nm,
                labels.WALLS:                       self.model.walls,
                labels.SHIELDINGS:                  self.model.shieldings,
                labels.CRITICAL_POINTS:             self.model.critical_points,
                labels.FLOORPLAN:                   self.model,
                labels.PIXEL_SIZE_CM:               self.model,
                labels.ORIGIN_CM:                   self.model,
                labels.LOAD_SAVE:                   self,
                labels.PREFERENCES:                 self.model,
                labels.CANVAS:                      self.model,
                labels.CRITICAL_POINT_REPORT_VIEW:  self.model,
                labels.NEW_PROJECT:                 self}

    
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
                labels.CRITICAL_POINT_REPORT_VIEW:  CriticalPointReportController,
                labels.NEW_PROJECT:                 NewProjectController}

    
        
    def create_controllers(self):
        controllers = {}
        
        shieldings = self.model.shieldings
        walls = self.model.walls
        for key, model in self.models.items():
            controller_type = self.controller_types[key]
            view = self.view.views[key]
            
            if key == labels.WALLS:                
                controllers[key] = controller_type(model=model, 
                                                   view = view,
                                                   shieldings=shieldings)
            elif key == labels.SHIELDINGS:                
                controllers[key] = controller_type(model=model, 
                                                   view = view,
                                                   walls=walls)
            elif key == labels.CANVAS:
                controllers[key] = controller_type(model=model, 
                                                   view = view,
                                                   dosemapper=self.dosemapper)
            elif key == labels.CRITICAL_POINT_REPORT_VIEW:
                controllers[key] = controller_type(model=model, 
                                                   view = view,
                                                   dosemapper=self.dosemapper)
            else:
                controllers[key] = controller_type(model=model, 
                                                   view = view)
        
        
        
        for label in [labels.WALLS, labels.SOURCES_CT, labels.SOURCES_NM,
                      labels.SOURCES_XRAY, labels.ORIGIN_CM, 
                      labels.PIXEL_SIZE_CM, labels.CRITICAL_POINTS]:
        
            controllers[label].mpl_controller = controllers[labels.CANVAS]
            
        
        
        return controllers


        
        
    def set_callbacks(self):

        
        
        for label, tab in self.view.toolbox_tabs.items():
            callback = lambda index, label=label: self.tab_selected(index, label)
            tab.currentChanged.connect(callback)
            
        self.view.toolbox.currentChanged.connect(self.toolbox_selected)

        
        # {develop}
        mouse = self.controllers[labels.CANVAS].mouse
        mouse.connect(self, mouse.MOVE_EVENT, self.view.set_status_text)
        
        
        
    def new_floorplan(self, floorplan):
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
                
        if self.model.floorplan.geometry.locked:
            self.view.set_tab_enabled(labels.PIXEL_SIZE_CM, False)
            self.view.set_tab_enabled(labels.ORIGIN_CM, False)
            
        else:
            self.view.set_tab_enabled(labels.PIXEL_SIZE_CM, True)      
            self.view.set_tab_enabled(labels.ORIGIN_CM, True)
        
        
    def toolbox_selected(self, index):
        text = self.view.toolbox.itemText(index)
        tab_index = self.view.toolbox_tabs[text].currentIndex()
        self.tab_selected(tab_index, text)           
        
    def tab_selected(self, index, label):
        text = self.view.toolbox_tabs[label].tabText(index)
        
        if text == labels.PIXEL_SIZE_CM:
            self.mpl_controller.pixel_size.update()
            if isinstance(self.model.floorplan.geometry, MeasuredGeometry):
                self.mpl_controller.pixel_size.set_visible(True)
                if not self.mpl_controller.pixel_size.get_visible():
                    raise RuntimeError
            self.mpl_controller.origin.set_visible(False)
        elif text == labels.ORIGIN_CM:
            
            self.mpl_controller.pixel_size.set_visible(False)
            self.mpl_controller.origin.set_visible(True)
        else:
            self.mpl_controller.pixel_size.set_visible(False)
            self.mpl_controller.origin.set_visible(False)
        
        if text == labels.SHIELDINGS:
            wall = self.model.walls.selected_item
            if wall is not None:
                shielding = self.model.get_shielding_by_name(wall.shielding)
                self.model.shieldings.selected_item = shielding
        elif text in [labels.WALLS, labels.SOURCES_CT, labels.SOURCES_NM,
                      labels.CRITICAL_POINTS, labels.SOURCES_XRAY]:
            self.controllers[text].model_to_view()
 
    def set_selected_item(self, item):
        # set edit menu to focus when an item is picked in the plot
        
        if item is not None:
            self.view.set_focus(item.label)

       
def main(model=None, controller=None, dm=None):
        app = QApplication([])
        
        controller = MainController(model=model, dosemapper=dm)
        window = controller.view
        window.show()    
        app.exec_()
    
if __name__ == "__main__":  
    from pyrateshield.dosemapper import Dosemapper

    project = '/Users/marcel/git/pyrateshield/example_projects/Lu-177.psp'
    #project = '/Users/marcel/git/pyrateshield/example_projects/SmallProject/project.psp'
    #project = 'C:\\Users\\757021\\git\\pyrateshield\\example_projects\\SmallProject\\project.psp'
    model = Model.load_from_project_file(project)
    
    app = QApplication([])
    
    with Dosemapper() as dm:
        controller = MainController(model=model, dosemapper=dm)
        window = controller.view
        window.show()    
        app.exec_()
        

