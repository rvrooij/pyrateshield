from pyrateshield.gui.item_views import (EditPixelSizeView, EditShieldingView, 
                                         EditCriticalPointsView,  
                                         EditSourceView, EditSourcesNMView,
                                         EditWallsView)
from PyQt5 import QtCore, QtWidgets
#from PyQt5.QtGui import QPixmap, QColor, QIcon
from PyQt5.QtWidgets import QToolBox, QStackedWidget, QListWidget, QScrollArea, QAction, QActionGroup, QTabWidget
from pyrateshield.gui.mpl_view import MplView
from pyrateshield import labels



class MainView(QtWidgets.QMainWindow):
    def __init__(self):
        super(MainView, self).__init__()
        self.menu = MainMenuView(self)
        self.create_widgets()
        #self.layout_widgets()
        self.show()
        
        
    def create_widgets(self):
        self.mpl_view = MplView()
        
        self.item_container = QToolBox() #QTabWidget()
        
        
        tabs = {labels.SOURCES_NM:  EditSourcesNMView(),
                #labels.SOURCES_CT: EditSourceView(labels.SOURCES_CT),
                #labels.SOURCES_XRAY: EditSourceView(labels.SOURCES_XRAY),
                labels.CRITICAL_POINTS: EditCriticalPointsView(),
                #labels.SHIELDING: EditShieldingView(),
                #labels.PIXEL_SIZE_CM: EditPixelSizeView()
                labels.WALLS: EditWallsView()
                }
        
        self.item_views = tabs
        
        for name, tab in self.item_views.items():
            self.item_container.addItem(tab, name)
            
        
        hbox = QtWidgets.QSplitter()
        hbox.addWidget(self.mpl_view)
        hbox.addWidget(self.item_container)

        self.setCentralWidget(hbox)
        
        #self.dose_map_button = QtWidgets.QPushButton("View Dosemap")
    
       # self.source_button = QtWidgets.QPushButton("Add source")
    
        #self.source_edit_button = QtWidgets.QPushButton("Edit source")
        
        
        # self.create_source_manager_widget()
        
        # self.critical_point_creation = 
        # self.wall_creation = EditWallView()
        # self.shielding_creation = 
        
        # self.create_action_list()
        
        
        
        
        # self.wall_edit_buttons = QtWidgets.QGroupBox("Pick a wall to edit")
        # self.wall_layout = QtWidgets.QVBoxLayout(self.wall_edit_buttons)
        # self.scroll_wall_buttons = QScrollArea()
        # self.scroll_wall_buttons.setWidget(self.wall_edit_buttons)
        
        # self.critical_point_buttons = QtWidgets.QGroupBox("Pick a critical point to edit")
        # self.critical_points_layout = QtWidgets.QVBoxLayout(self.critical_point_buttons)
        # self.scroll_critical_point = QScrollArea()
        # self.scroll_critical_point.setWidget(self.critical_point_buttons)
        
        # self.shielding_edit_buttons = QtWidgets.QGroupBox("Pick a shielding to edit")
        # self.shielding_layout = QtWidgets.QVBoxLayout(self.shielding_edit_buttons)
        # self.scroll_shielding_buttons = QScrollArea()
        # self.scroll_shielding_buttons.setWidget(self.shielding_edit_buttons)
        
        #self.source_edit_button.clicked.connect(self.source_list_button_callback)
        
        
        #self.create_stack()


    def create_source_manager_widget(self):
        self.source_manager = EditSourceView(parent=self)
        
        # self.source_manager.state_changed.connect(self.showlayout_button_callback)

        
        
        self.source_creation = QTabWidget()

        self.source_creation.addTab(self.NM_creation, "NM")
        self.source_creation.addTab(self.CT_creation, "CT")
        self.source_creation.addTab(self.Xray_creation, "Xray")


        '''
        QtWidgets.QGroupBox("Pick a source to edit")
        self.source_button_layout = QtWidgets.QVBoxLayout(self.source_buttons)
        self.scroll_source_buttons = QScrollArea()
        self.scroll_source_buttons.setWidget(self.source_buttons)
        self.scroll_source_buttons.setWidgetResizable(True)
        self.scroll_source_buttons.setFixedHeight(400)
        '''
    def layout_widgets(self):

        self.scroll_critical_point.setWidgetResizable(True)
        self.scroll_critical_point.setFixedHeight(400)


        self.scroll_wall_buttons.setWidgetResizable(True)
        self.scroll_wall_buttons.setFixedHeight(400)


        self.scroll_shielding_buttons.setWidgetResizable(True)
        self.scroll_shielding_buttons.setFixedHeight(400)
        
        
        leftside = QtWidgets.QWidget()

        layout2 = QtWidgets.QVBoxLayout(leftside)
        layout2.addWidget(self.dose_map_button)

        layout2.addWidget(self.list)
        layout2.addWidget(self.stack)


        
    
    def create_action_list(self):
        self.list = QListWidget()
        self.list.insertItem(0, 'Add Source')
        self.list.insertItem(1, 'Edit Sources')
        self.list.insertItem(2, 'Add Critical points')
        self.list.insertItem(3, 'Edit Critical points')
        self.list.insertItem(4, 'Add wall')
        self.list.insertItem(5, 'Edit Wall')
        self.list.insertItem(6, 'Add shielding')
        self.list.insertItem(7, 'Edit shielding')
        


    # def create_pixel_size_widget(self):
    #     self.pixel_size = ScaleEditWidget(self.model.floor_plan)
        
    #     if self.model.floor_plan.pixel_size_cm == 0:
    #         self.pixel_size.show()
            
    #     self.coords.connect(self.pixel_size.set_position)


    def create_stack(self):
        self.stack = QStackedWidget(self)
        self.stack.addWidget(self.source_creation)
        self.stack.addWidget(self.source_manager)
        self.stack.addWidget(self.critical_point_creation)
        self.stack.addWidget(self.scroll_critical_point)
        self.stack.addWidget(self.wall_creation)
        self.stack.addWidget(self.scroll_wall_buttons)
        self.stack.addWidget(self.shielding_creation)
        self.stack.addWidget(self.scroll_shielding_buttons)
        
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

        self.quickmap_button = QtWidgets.QPushButton("View Dosemap")
        
        
        
        engine_menu = option_menu.addMenu('Calculation engines')

        self.select_quickmap_action = QAction('Use QuickMap', view)
        self.select_pyshield_action = QAction('Use Pyshield', view)

        self.select_quickmap_action.setCheckable(True)
        self.select_pyshield_action.setCheckable(True)

        self.select_quickmap_action.setStatusTip('Use Quickmap for the calculations')
        self.select_pyshield_action.setStatusTip('Use Pyshield for the calculations')

    
        engine_menu.addAction(self.select_quickmap_action)
        engine_menu.addAction(self.select_pyshield_action)
        
        action_group_engine = QActionGroup(view)

        action_group_engine.addAction(self.select_pyshield_action)
        action_group_engine.addAction(self.select_quickmap_action)
   
        
if __name__ == "__main__":
    def main():
        app = QtWidgets.QApplication([])
        window = MainView()
        window.show()    
        app.exec_()
    
    
    main()
    #     self.statusbar = statusbar
    #     self.statusbar.showMessage('Welcome to pyrateshield')
        
        
        
    #     # self.critical_point_dialog = QtWidgets.QMessageBox()
    #     # self.critical_point_dialog.setWindowTitle("Critical Point Info Log")

    #     self.viewer = viewer.MplViewer()
    #     self.viewer.coordinate.connect(self.printcoords)
    #     self.viewer.picker.connect(self.wall_picker)

    #     self.menubar = self.create_menu_bar()
        
    #     self.create_widgets()
        
        
    # def create_menu_bar(self):
        
        
    #     return menubar


    # def set_call_backs(self):
        