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

class MainController():
    _critical_points_controller = None
    def __init__(self, dosemapper, model=None, view=None):
        
        if model is None:
            model = Model()
            
            
        if view is None:
            view = MainView()
        
        self.dosemapper = dosemapper
            
        self.model = model
        
        self.model.match_extent_to_floor_plan()  # enforce for now
        self.view = view
        
        self.create_controllers()
        
        self.set_callbacks()
        
        # display model
        self.mpl_controller.plot()
        
    def load_new_model(self, model):
        model.match_extent_to_floor_plan()
        self.mpl_controller.view.clear()
        self.model = model
        self.mpl_controller.model = model
        self.mpl_controller.refresh()
        
        
        
        simple_controllers = (self.source_ct_controller, 
                              self.sources_xray_controller,
                              self.source_nm_controller,
                              self.critical_points_controller)
     
        
        simple_models = (self.model.sources_ct,
                         self.model.sources_xray,
                         self.model.sources_nm,
                         self.model.critical_points)
                         
        for controller, model in zip(simple_controllers, simple_models):
            controller.model = model
            if len(model) > 0:
                controller.active_item = model[0]
            else:
                controller.view.clear()
                
        self.wall_controller.model = self.model.walls
        self.wall_controller.shieldings = self.model.shieldings
        self.wall_controller.update_shieldings()
        if len(self.model.walls) > 0:
            self.wall_controller.active_item = self.model.walls[0]
        else:
            self.wall_controller.view.clear()
            
        self.shielding_controller.model = self.model.shieldings
        self.shielding_controller.walls = self.model.walls
        
        if len(self.model.shieldings) > 0:
            self.shielding_controller.active_item = self.model.shieldings[0]
        else:
            self.shielding_controller.view.clear()
            
        self.floorplan_controller.model = self.model.floor_plan
        self.floorplan_controller.update_from_model()
        
        self.origin_controller.model = self.model
        self.origin_controller.update_view()
        
        self.pixel_size_controller.model = self.model.floor_plan
        self.pixel_size_controller.update_view_by_model()
        
        self.load_save_controller.model = self.model
        
        self.preference_controller.model = self.model
        self.preference_controller.update_from_model()
        
        
        
        
        
        
        
        
        
                
        
             
        
        
    def create_controllers(self):
        
        self.mpl_controller = MplController(self.dosemapper, model=self.model,
                                            view=self.view.dose_map_result.mpl_view)
        
        self.critical_points_controller = self.create_critical_points_controller()
        self.source_nm_controller = self.create_source_nm_controller()
        self.wall_controller = self.create_wall_controller()
        self.shielding_controller = self.create_shielding_controller()
        self.source_ct_controller = self.create_source_ct_controller()
        self.sources_xray_controller = self.create_source_xray_controller()
        self.pixel_size_controller = self.create_pixel_size_controller()
        self.origin_controller = self.create_origin_controller()       
        self.floorplan_controller = self.create_floorplan_controller()
        
        self.load_save_controller = self.create_load_save_controller()
        self.preference_controller = self.create_preference_controller()
        
   
        
    
        
        

        
    def set_callbacks(self):
        
        # update shielding dropdown list for walls when shieldings change
        
        # 1 when active item is edited
        callback = partial(self.update_shieldings_callback, action='update')
        self.shielding_controller.view.active_item_update.connect(callback)
        
        # 2 when new shielding is added
        callback = partial(self.update_shieldings_callback, action='new')
        self.shielding_controller.view.new_item.connect(callback)
        
        # 3 when shielding is deleted
        callback = partial(self.update_shieldings_callback, action='delete')
        self.shielding_controller.view.delete_item.connect(callback)
        
        # connect other controllers
        controllers = [self.critical_points_controller,
                       self.source_nm_controller,
                       self.source_ct_controller,
                       self.sources_xray_controller,
                       self.wall_controller] 
        
        # update plot after edit wall, source, shielding  or criticial point 
        for controller in controllers:
            callback = self.mpl_controller.update_item
            controller.view.active_item_update.connect(callback)
            
            
            callback = self.mpl_controller.delete_item
            controller.view.delete_item.connect(callback)
            
            callback = self.mpl_controller.new_item
            controller.view.new_item.connect(callback)
          
        # enable picking of walls, critical points and sources on plot
        self.mpl_controller.view.pick.connect(self.object_picked)
        
        
        # button callbacks
        callback = self.mpl_controller.show_dose_map
        self.view.dose_map_result.dose_map_button.clicked.connect(callback)
        
        callback = self.mpl_controller.refresh
        self.view.dose_map_result.refresh_button.clicked.connect(callback)
        
        callback = self.calculate_critical_points
        button = self.view.critical_point_result.critical_point_button
        button.clicked.connect(callback)
        
        
        # handle changes to origin pixel size and floor plan
        
        callback = self.mpl_controller.refresh
        self.origin_controller.view.origin_changed.connect(callback)
        self.pixel_size_controller.view.pixel_size_changed.connect(callback)
        self.floorplan_controller.view.floorplan_changed.connect(callback)
        
        # load new models
        callback = self.load_new_model
        self.load_save_controller.view.new_project_loaded.connect(callback)
        
        # {develop}
        self.mpl_controller.mouse.move.connect(self.view.set_status_text)
     
    def calculate_critical_points(self):
        pd_report = self.model.get_criticical_points()
        table_model = PandasModel(pd_report)
        self.view.critical_point_result.table_view.setModel(table_model)
        
    def update_shieldings_callback(self, item=None, action=None):
        # the wall controller needs to be updated and the mpl_controller
        # qt connect handles only single connect. Connect to here and 
        # handle updates
        self.wall_controller.update_shieldings()
        
        if action == 'update':
            self.mpl_controller.update_item(item)
            
        if action == 'delete':
            self.mpl_controller.delete_item(item)
            
        if action == 'new':
            self.mpl_controller.add_new_mpl_item(item)
            

    def object_picked(self, item):
        # set edit menu to focus when an item is picked in the plot
        if isinstance(item, Wall):
            self.view.set_focus(labels.WALLS)
            self.wall_controller.active_item = item
        elif isinstance(item, SourceNM):
            self.view.set_focus(labels.SOURCES_NM)
            self.source_nm_controller.active_item = item
        elif isinstance(item, SourceCT):
            self.view.set_focus(labels.SOURCES_CT)
            self.source_ct_controller.active_item = item
        elif isinstance(item, SourceXray):
            self.view.set_focus(labels.SOURCES_XRAY)
            self.source_ct_controller.active_item = item
        elif isinstance(item, CriticalPoint):
            self.view.set_focus(labels.CRITICAL_POINTS)
            self.critical_points_controller.active_item = item


    def create_load_save_controller(self):
        view = self.view.item_views[labels.LOAD_SAVE]
        controller = LoadSaveController(view=view,
                                        model=self.model)
        
        return controller
    
    def create_preference_controller(self):
        view = self.view.item_views[labels.PREFERENCES]
        controller = PreferenceController(view=view,
                                          model=self.model)
        
        return controller

    def create_floorplan_controller(self):
        view = self.view.item_views[labels.FLOOR_PLAN]
        controller = EditFloorplanController(view=view,
                                         model=self.model.floor_plan)
        
        return controller
    
    def create_origin_controller(self):
        view = self.view.item_views[labels.ORIGIN_CM]
        controller = EditOriginController(view=view,
                                          model=self.model,
                                          mpl_controller=self.mpl_controller)
                                         
        return controller
        
    
    def create_pixel_size_controller(self):
        view = self.view.item_views[labels.PIXEL_SIZE_CM]
        controller = EditPixelSizeController(view=view,
                                             model=self.model.floor_plan,
                                             mpl_controller=self.mpl_controller)
        return controller
    
        
        
        
    def create_shielding_controller(self):
        view = self.view.item_views[labels.SHIELDING]
        controller = EditShieldingController(view=view, 
                                             model=self.model.shieldings,
                                             walls=self.model.walls)
                                             
        return controller 
    
    def create_wall_controller(self):
        view = self.view.item_views[labels.WALLS]
        controller = EditWallsController(view=view,
                                         model=self.model.walls, 
                                         shieldings=self.model.shieldings,
                                         mpl_controller=self.mpl_controller)
                                         
        return controller
    
    
    def create_source_nm_controller(self):
        view = self.view.item_views[labels.SOURCES_NM]
        controller = EditSourcesNMController(view=view, 
                                             model=self.model.sources_nm,
                                             mpl_controller=self.mpl_controller)
        
        return controller
    
    def create_source_ct_controller(self):
        view = self.view.item_views[labels.SOURCES_CT]
        controller = EditSourceCTController(view=view, 
                                            model=self.model.sources_ct,
                                            mpl_controller=self.mpl_controller)
        
        return controller
    
    def create_source_xray_controller(self):
        view = self.view.item_views[labels.SOURCES_XRAY]
        controller = EditSourceXrayController(view=view, 
                                              model=self.model.sources_xray,
                                              mpl_controller=self.mpl_controller)
       
        return controller
    

    def create_critical_points_controller(self):
        view = self.view.item_views[labels.CRITICAL_POINTS]
        controller = EditCriticalPointsController(view=view, 
                                                  model=self.model.critical_points,
                                                  mpl_controller=self.mpl_controller)
        
        return controller
    
    

        
def main(model=None, controller=None):
        app = QApplication([])
        
        controller = MainController(model=model)
        window = controller.view
        window.show()    
        app.exec_()
    
if __name__ == "__main__":  
    import yaml
    with open('../test_model_in.yml') as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    
    main(model=None)
        
