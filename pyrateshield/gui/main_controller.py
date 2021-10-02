from pyrateshield.gui.main_view import MainView
from pyrateshield.model import Model, Plotstyle, PandasModel
from PyQt5.QtWidgets import QApplication
from pyrateshield.gui.mpl_controller import MplController
from PyQt5 import QtWidgets
from functools import partial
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

from pyrateshield.model_items import (Wall, 
                                      SourceNM, 
                                      SourceXray, 
                                      SourceCT, 
                                      CriticalPoint)
from pyrateshield import labels

class CriticalPointReportController:
    def __init__(self, view=None, model=None):
        self.view = view
        self.model = model
        
        callback = self.calculate_critical_points
        button = self.view.critical_point_button
        button.clicked.connect(callback)
        
    def calculate_critical_points(self):
        pd_report = self.model.get_criticical_points()
        table_model = PandasModel(pd_report)
        
        self.view.table_view.setModel(table_model)
        
class MainController():
    _critical_points_controller = None
    def __init__(self, dosemapper=None, model=None, view=None):
        
        if model is None:
            model = Model()
            
            
        if view is None:
            view = MainView()
        
        self.dosemapper = dosemapper
            
        self.model = model
        
        self.model.match_extent_to_floorplan()  # enforce for now
        self.view = view
        
        self.controllers = self.create_controllers()
        
        self.set_callbacks()
        
        # display model
        self.controllers[labels.CANVAS].plot()
        
    def load_new_model(self, model):
        model.match_extent_to_floorplan()
        
        self.model=model

        for key, model in self.models.items():
            controller = self.controllers[key]
            controller.model = model
            
        self.controllers[labels.WALLS].shieldings = self.model.shieldings
        self.controllers[labels.WALLS].model_to_view()
        
        self.controllers[labels.SHIELDINGS].walls = self.model.walls
        self.controllers[labels.SHIELDINGS].model_to_view()
        
        self.controllers[labels.CANVAS].plot()

    @property    
    def models(self):
        return {labels.SOURCES_CT:                  self.model.sources_ct,
                labels.SOURCES_XRAY:                self.model.sources_xray,
                labels.SOURCES_NM:                  self.model.sources_nm,
                labels.WALLS:                       self.model.walls,
                labels.SHIELDINGS:                  self.model.shieldings,
                labels.CRITICAL_POINTS:             self.model.critical_points,
                labels.FLOORPLAN:                   self.model.floorplan,
                labels.PIXEL_SIZE_CM:               self.model.floorplan,
                labels.ORIGIN_CM:                   self.model,
                labels.LOAD_SAVE:                   self.model,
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
        
        # update shielding dropdown list for walls when shieldings change
        
        # 1 when active item is edited
        controller = self.controllers[labels.SHIELDINGS]
        callback = partial(self.update_shieldings_callback, action='update')
        controller.view.active_item_update.connect(callback)
        
        # 2 when new shielding is added
        callback = partial(self.update_shieldings_callback, action='new')
        controller.view.new_item.connect(callback)
        
        # 3 when shielding is deleted
        callback = partial(self.update_shieldings_callback, action='delete')
        controller.view.delete_item.connect(callback)
 
        
        # update plot after edit wall, source, shielding  or criticial point 
        mpl_controller = self.controllers[labels.CANVAS]
        
        for label in [labels.SOURCES_NM, 
                      labels.SOURCES_CT, 
                      labels.SOURCES_XRAY, 
                      labels.SHIELDINGS,
                      labels.WALLS]:
            
            controller = self.controllers[label]
            callback = mpl_controller.mpl_items.update_item
            controller.view.active_item_update.connect(callback)
    
            
            callback = mpl_controller.mpl_items.delete_item
            controller.view.delete_item.connect(callback)
            
            callback = mpl_controller.mpl_items.new_item
            controller.view.new_item.connect(callback)
          
        # enable picking of walls, critical points and sources on plot
        mpl_controller.view.pick.connect(self.object_picked)

        
        # handle changes to origin pixel size and floor plan
        
        callback = self.controllers[labels.CANVAS].refresh
        view = self.view.views[labels.ORIGIN_CM]
        view.origin_changed.connect(callback)
        view = self.view.views[labels.PIXEL_SIZE_CM]
        view.pixel_size_changed.connect(callback)
        view = self.view.views[labels.FLOORPLAN]
        view.floorplan_changed.connect(callback)
        
        # load new models
        callback = self.load_new_model
        view = self.view.views[labels.LOAD_SAVE]
        view.new_project_loaded.connect(callback)
        
        # {develop}
        mouse = self.controllers[labels.CANVAS].mouse
        mouse.connect(self, mouse.MOVE_EVENT, self.view.set_status_text)
     

        
    def update_shieldings_callback(self, item=None, action=None):
        # the wall controller needs to be updated and the mpl_controller
        # qt connect handles only single connect. Connect to here and 
        # handle updates
        self.wall_controller.update_shieldings()
        
        if action == 'update':
            self.mpl_controller.mpl_items.update_item(item)
            
        if action == 'delete':
            self.mpl_controller.mpl_items.delete_item(item)
            
        if action == 'new':
            self.mpl_controller.mpl_items.new_item(item)
            

    def object_picked(self, item):
        # set edit menu to focus when an item is picked in the plot
        
        
        self.view.set_focus(item.label)
        self.controllers[item.label].active_item = item

        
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
   
        
