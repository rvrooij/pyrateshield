from pyrateshield.gui.item_views import (EditPixelSizeView, 
                                         EditShieldingView, 
                                         EditCriticalPointsView,  
                                         EditSourcesNMView,
                                         EditWallsView,
                                         EditSourceCTView, 
                                         EditSourceXrayView,
                                         EditOriginView,
                                         EditFloorplanView,
                                         EditViewBase,
                                         LoadSaveView,
                                         PreferencesView)

#from PyQt5.QtGui import QPixmap, QColor, QIcon
from PyQt5.QtWidgets import (QWidget, QGridLayout, QLabel, QToolBox, QAction, 
                             QActionGroup, QTabWidget, QMainWindow, QSplitter, 
                             QApplication, QPushButton, QTableView)
                             


from pyrateshield.gui.mpl_view import MplView
from pyrateshield import labels



        

class ResultDosemapView(EditViewBase):
    def create_widgets(self):
        self.dose_map_button        = QPushButton("View Dose Map")
        self.save_dose_map_button   = QPushButton("Save Current View")
        self.refresh_button         = QPushButton("Refresh {develop}")
        self.mpl_view = MplView()
        
        
    def create_layout(self):
        ncols = 3
        
        row = 0
        
        self.layout.addWidget(self.mpl_view, row, 0, 1, ncols)
        
        
        row += 1
        self.layout.addWidget(self.dose_map_button, row, 0)
        self.layout.addWidget(self.save_dose_map_button, row, 1)
        self.layout.addWidget(self.refresh_button , row, 2)
        
class ResultCriticalPointView(EditViewBase):
    def create_widgets(self):
        self.critical_point_button        = QPushButton("Calculate Critical Points")
        self.save_critcial_point_button   = QPushButton("Save To Excel")
        
        self.table_view             = QTableView()
        #self.table_view.setRowCount(100)
        #self.table_view.setColumnCount(5)
        
    def create_layout(self):
        ncols = 2
        
        row = 0
        
        self.layout.addWidget(self.table_view, row, 0, 1, ncols)
    
        row += 1
        
        self.layout.addWidget(self.critical_point_button, row, 0)
        self.layout.addWidget(self.save_critcial_point_button, row, 1)

        
        
        
        
        
    


        
        

class MainView(QMainWindow):
    def __init__(self):
        super(MainView, self).__init__()
        self.menu = MainMenuView(self)
        self.create_widgets()
        self.create_layout()
        self.show()
    
    def set_focus(self, model_type):
        if model_type in (labels.WALLS, labels.SHIELDINGS):
            self.item_container.setCurrentWidget(self.shielding_container)
            focus_widget = self.shielding_views[model_type]
            self.shielding_container.setCurrentWidget(focus_widget)
            
        elif model_type in (labels.SOURCES_CT, labels.SOURCES_NM, 
                            labels.SOURCES_XRAY):
            self.item_container.setCurrentWidget(self.source_container)
            focus_widget = self.source_views[model_type]
            self.source_container.setCurrentWidget(focus_widget)
        elif model_type in (labels.CRITICAL_POINTS, ):
            
            self.item_container.setCurrentWidget(self.point_container)
            focus_widget = self.point_views[model_type]
            self.shielding_container.setCurrentWidget(focus_widget)
            
        elif model_type in (labels.FLOOR_PLAN,labels.PIXEL_SIZE_CM, 
                            labels.ORIGIN_CM):
            
            self.item_container.setCurrentWidget(self.floor_plan_container)
            focus_widget = self.geometry_views[model_type]
            self.wall_container.setCurrentWidget()
            
            
    @property
    def status_text(self):
        return self.status_label.text()
    
    def set_status_text(self, text):
        self.status_text = text
    
    @status_text.setter
    def status_text(self, text):
        self.status_label.setText(str(text))

    def create_widgets(self):
        self.status_label = QLabel()
        
        self.statusbar = self.statusBar()
        self.statusbar.addWidget(self.status_label)
        
        self.status_text = "statusbar"
        
        
        

        self.critical_point_button = QPushButton("Calculate Critical Points")
        self.save_critical_points = QPushButton("Save to Excel")
        

        
        

        self.source_views = {labels.SOURCES_NM:  EditSourcesNMView(),
                             labels.SOURCES_CT: EditSourceCTView(),
                             labels.SOURCES_XRAY: EditSourceXrayView()}
                                       
        self.point_views  =  {labels.CRITICAL_POINTS: EditCriticalPointsView()}
        
        self.shielding_views = {labels.WALLS: EditWallsView(),
                          labels.SHIELDING: EditShieldingView()}
                     
        self.geometry_views = {labels.FLOOR_PLAN: EditFloorplanView(),
                               labels.PIXEL_SIZE_CM: EditPixelSizeView(),
                               labels.ORIGIN_CM: EditOriginView()}
        
        self.project_views = {labels.LOAD_SAVE: LoadSaveView(),
                              labels.PREFERENCES: PreferencesView()}
                         
        self.source_container = QTabWidget()
        self.shielding_container = QTabWidget()
        self.point_container = QTabWidget()
        self.floorplan_container = QTabWidget()
        self.project_container = QTabWidget()
        
        self.item_container = QToolBox()
        self.result_container = QTabWidget()
        self.main_container = QSplitter()
        
       
        
        
        # used by controller
        self.item_views = {**self.source_views, **self.shielding_views, 
                           **self.point_views, **self.geometry_views,
                           **self.project_views}
               
        
    def create_layout(self):
        for name, tab in self.source_views.items():
            self.source_container.addTab(tab, name)
               
        for name, tab in self.shielding_views.items():
            self.shielding_container.addTab(tab, name)
            
        for name, tab in self.point_views.items():
           self.point_container.addTab(tab, name)
            
        for name, tab in self.geometry_views.items():
            self.floorplan_container.addTab(tab, name)
            
        for name, tab in self.project_views.items():
            self.project_container.addTab(tab, name)
        
    
        self.item_container.addItem(self.source_container, 
                                    "Sources NM, CT, XRAY")
        
        self.item_container.addItem(self.shielding_container, 
                                    "Walls && Shieldings")
        
        self.item_container.addItem(self.point_container, 
                                    "Critical Points")
        
        self.item_container.addItem(self.floorplan_container,
                                    labels.FLOOR_PLAN)
        
        self.item_container.addItem(self.project_container, 
                                    "Project")
        
        self.dose_map_result = ResultDosemapView()
        self.critical_point_result = ResultCriticalPointView()
        
        self.result_container.addTab(self.dose_map_result, "Dosemap")
        self.result_container.addTab(self.critical_point_result, 
                                      "Critical Points")
    
       
        self.main_container.addWidget(self.result_container)
        
        self.main_container.addWidget(self.item_container)

        self.setCentralWidget(self.main_container)
        self.setContentsMargins(10, 10, 10, 10)
        

    
class MainMenuView():
    def __init__(self, view):
        self.menubar = view.menuBar()
        
        file_menu = self.menubar.addMenu('&File')
        option_menu = self.menubar.addMenu('&Options')

        self.exit_action = QAction('Return to Menu', view)
        self.exit_action.setShortcut('Ctrl+Q')
        self.exit_action.setStatusTip('Return')
        
        file_menu.addAction(self.exit_action)

        self.saveAct = QAction('Save project', view)
        self.saveAct.setShortcut('Ctrl+S')
        self.saveAct.setStatusTip('Save project')
        
        file_menu.addAction(self.saveAct)

        self.critPoint_Report = QAction('Export critical points report', view)
        self.critPoint_Report.setStatusTip('Generate and save the rapport for the critical points')
        
        file_menu.addAction(self.critPoint_Report)

        self.edit_pixel_size_action = QAction('Change pixel_size', view)
        self.edit_pixel_size_action.setShortcut('Ctrl+M')
        self.edit_pixel_size_action.setStatusTip('Measure pixel_size')
        
        option_menu.addAction(self.edit_pixel_size_action)

        self.dosemap_button = QPushButton("View Dosemap")
        
        engine_menu = option_menu.addMenu('Calculation engines')

        self.select_radtracer_action = QAction('Use Radtracer', view)
        self.select_pyshield_action = QAction('Use Pyshield', view)

        self.select_radtracer_action.setCheckable(True)
        self.select_pyshield_action.setCheckable(True)

        self.select_radtracer_action.setStatusTip('Use Radtracer for the calculations')
        self.select_pyshield_action.setStatusTip('Use Pyshield for the calculations')

    
        engine_menu.addAction(self.select_radtracer_action)
        engine_menu.addAction(self.select_pyshield_action)
        
        action_group_engine = QActionGroup(view)

        action_group_engine.addAction(self.select_pyshield_action)
        action_group_engine.addAction(self.select_radtracer_action)
   
        
if __name__ == "__main__":
    def main():
        app = QApplication([])
        window = MainView()
        window.show()    
        app.exec_()
    
    
    main()

        
