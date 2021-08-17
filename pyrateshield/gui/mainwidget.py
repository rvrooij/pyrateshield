
from PyQt5 import QtCore, QtWidgets
#from PyQt5.QtGui import QPixmap, QColor, QIcon
from PyQt5.QtWidgets import QStackedWidget, QListWidget, QScrollArea, QAction, QActionGroup, QTabWidget


from pyrateshield.gui.managers import SourceView, SourceManagerView
from pyrateshield.gui import viewer
# from pyrateshield.gui.ModelEditWidgets import SourceManager, SourceCreationWidget, SourceEditWidget, QTabWidget, \
#     CriticalPointCreationWidget, CriticalPointEditWidget, WallCreationWidget, WallEditWidget, ScaleEditWidget, \
#     QActionGroup, QFileDialog, ShieldingCreationWidget, ShieldingEditWidget
#from pyrateshield.gui.layout import Layout
#from pyrateshield import __pkg_root__
import pandas as pd
import datetime as dt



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
    
    
    def callbacks(self):
        self.exit_action.triggered.connect(self.return_to_menu_button_callback)
        self.saveAct.triggered.connect(self.save_to_yaml_button_callback)
        self.critPoint_Report.triggered.connect(self.export_critical_points)
        self.edit_pixel_size_action.triggered.connect(self.change_pixel_size)
        self.select_pyshield_action.triggered.connect(self.select_pyshield_callback)
        self.select_quickmap_action.triggered.connect(self.select_quickmap_callback)
        self.quickmap_button.clicked.connect(self.quickmap_button_callback)
        
        self.NM_creation.done.connect(self.source_manager.update_source_list)
        self.NM_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.NM_creation.source_widget.set_position)
        
        self.CT_creation.done.connect(self.source_manager.update_source_list)
        self.CT_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.CT_creation.source_widget.set_position)


        self.Xray_creation.done.connect(self.source_manager.update_source_list)
        self.Xray_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.Xray_creation.source_widget.set_position)
        
        self.critical_point_creation.done.connect(self.showlayout_button_callback)
        
        self.wall_creation.done.connect(self.showlayout_button_callback)
        self.viewer.coordinate.connect(self.printcoords)
        
        self.pixel_size.PreviewCoords.connect(self.ShowPreviewLine)
        self.pixel_size.triggerShowlayout.connect(self.showlayout_button_callback)
        
        self.dosemap_button.clicked.connect(self.quickmap_button_callback)
        self.source_button.clicked.connect(self.source_button_callback)
        
        self.source_edit_button.clicked.connect(self.source_list_button_callback)
        
        self.viewer.picker.connect(self.wall_picker)
        
        self.list.currentRowChanged.connect(self.display)
        
        
class MainView(QtWidgets.QMainWindow):
    def __init__(self):
        super(MainView, self).__init__()
        self.menu = MainMenuView(self)
        self.create_widgets()
        self.layout_widgets()
        self.show()
        
        
    def create_widgets(self):
        
        self.dosemap_button = QtWidgets.QPushButton("View Dosemap")
    
        self.source_button = QtWidgets.QPushButton("Add source")
    
        self.source_edit_button = QtWidgets.QPushButton("Edit source")
        
        
        self.create_source_manager_widget()
        #self.create_critical_point_widget()
        #self.create_wall_widget()
        #self.create_shielding_widget()
        self.create_viewer()
        self.create_action_list()
        #self.create_pixel_size_widget()
        self.create_stack()


    def create_source_manager_widget(self):
        self.source_manager = SourceManagerView(parent=self)
        
        # self.source_manager.state_changed.connect(self.showlayout_button_callback)

        self.NM_creation = SourceView("NM")
        
        
        
        #self.CT_creation = SourceCreationWidget(self.model.sources_ct, "CT")
        
        
        
        #self.Xray_creation = SourceCreationWidget(self.model.sources_xray, "Xray")
        
        self.source_creation = QTabWidget()

        self.source_creation.addTab(self.NM_creation, "NM")
        #self.source_creation.addTab(self.CT_creation, "CT")
        #self.source_creation.addTab(self.Xray_creation, "Xray")



    # def create_critical_point_widget(self):
    #     self.critical_point_creation = CriticalPointCreationWidget(self.model.critical_points)
        
    #     self.coords.connect(self.critical_point_creation.set_position)
        
        
    # def create_wall_widget(self):
    #     self.wall_creation = WallCreationWidget(self.model.walls)
        
    #     self.coords.connect(self.wall_creation.set_position)

    # def create_shielding_widget(self):
    #     self.shielding_creation = ShieldingCreationWidget(self.model.shieldings)
    #     self.shielding_creation.done.connect(self.wall_creation.updateShieldings)


    def create_viewer(self):
        self.viewer = viewer.MplViewer()
        
        

        '''
        QtWidgets.QGroupBox("Pick a source to edit")
        self.source_button_layout = QtWidgets.QVBoxLayout(self.source_buttons)
        self.scroll_source_buttons = QScrollArea()
        self.scroll_source_buttons.setWidget(self.source_buttons)
        self.scroll_source_buttons.setWidgetResizable(True)
        self.scroll_source_buttons.setFixedHeight(400)
        '''
    def layout_widgets(self):
        self.critical_point_buttons = QtWidgets.QGroupBox("Pick a critical point to edit")
        self.critical_points_layout = QtWidgets.QVBoxLayout(self.critical_point_buttons)
        self.scroll_critical_point = QScrollArea()
        self.scroll_critical_point.setWidget(self.critical_point_buttons)
        self.scroll_critical_point.setWidgetResizable(True)
        self.scroll_critical_point.setFixedHeight(400)

        self.wall_edit_buttons = QtWidgets.QGroupBox("Pick a wall to edit")
        self.wall_layout = QtWidgets.QVBoxLayout(self.wall_edit_buttons)
        self.scroll_wall_buttons = QScrollArea()
        self.scroll_wall_buttons.setWidget(self.wall_edit_buttons)
        self.scroll_wall_buttons.setWidgetResizable(True)
        self.scroll_wall_buttons.setFixedHeight(400)

        self.shielding_edit_buttons = QtWidgets.QGroupBox("Pick a shielding to edit")
        self.shielding_layout = QtWidgets.QVBoxLayout(self.shielding_edit_buttons)
        self.scroll_shielding_buttons = QScrollArea()
        self.scroll_shielding_buttons.setWidget(self.shielding_edit_buttons)
        self.scroll_shielding_buttons.setWidgetResizable(True)
        self.scroll_shielding_buttons.setFixedHeight(400)
        
        
        leftside = QtWidgets.QWidget()

        layout2 = QtWidgets.QVBoxLayout(leftside)
        layout2.addWidget(self.dosemap_button)

        layout2.addWidget(self.list)
        layout2.addWidget(self.stack)

        hbox = QtWidgets.QSplitter()
        hbox.addWidget(leftside)
        hbox.addWidget(self.viewer)
        self.setCentralWidget(hbox)
    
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
        #self.stack.addWidget(self.critical_point_creation)
        #self.stack.addWidget(self.scroll_critical_point)
        #self.stack.addWidget(self.wall_creation)
        #self.stack.addWidget(self.scroll_wall_buttons)
        #self.stack.addWidget(self.shielding_creation)
        #self.stack.addWidget(self.scroll_shielding_buttons)
        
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
        

class MainController():
    def __init__(self, model=None, viewer=None):
        self.model = model
        self.viewer = viewer()
        self.update_from_model()
        
        
        


class RadMapperWidget(QtWidgets.QMainWindow):
    
    
    back = QtCore.pyqtSignal()
    coords = QtCore.pyqtSignal(list)

    
        
        
    


    
        
        
        

    def select_pyshield_callback(self):
        self.viewer.select_Pyshield()
        self.statusbar.showMessage('Pyshield is now used for the calculations')

    def select_quickmap_callback(self):
        self.viewer.select_Quickmap()
        self.statusbar.showMessage('Quickmap is now used for the calculations')
    def change_pixel_size(self):
        self.pixel_size.show()
        self.pixel_size.editPixelSizeCheck = True

    def return_to_menu_button_callback(self):
        self.back.emit()

    def save_to_yaml_button_callback(self):
        if self.layout.export_yaml(self.layoutfilename):
            self.statusbar.showMessage("Project saved successfully")

    def export_critical_points(self):
        path = str(QFileDialog.getExistingDirectory(self, "Select Directory"))
        if not path:
            self.statusbar.showMessage("Select a valid path")
        else:
            self.viewer.plot_quickmap(self.layout)
            self.viewer.canvas.fig.savefig('plot.png')
            self.showlayout_button_callback()
            #make object for pandas
            # shieldings = {
            #     'Name': [],
            #     'Color': []
            # }
            # for index, shielding in self.layout.Shieldings.items():
            #     shieldings['Name'].append(shielding.Name)
            #     shieldings['Color'].append(shielding.Color)

            crit_points = {'Name': [],
                           'occupancy factor': [],
                           'Dosis [' + self.layout.DisplayUnits + ']': []}

            for critical_point in self.layout.CriticalPoints:
                crit_points['Name'].append(critical_point.Name)
                crit_points['occupancy factor'].append(critical_point.OccupancyFactor)
                crit_points['Dosis [' + self.layout.DisplayUnits + ']'].append(self.viewer.critical_point_data(critical_point))

            df = pd.DataFrame(crit_points)
            # df2 = pd.DataFrame(shieldings)
            #save object into excel
            writer = pd.ExcelWriter(path + '/CriticalPointsReport' + dt.datetime.now().strftime("%H%M%S") + '.xlsx', engine='xlsxwriter')
            workbook = writer.book
            format = workbook.add_format({'num_format': '#,##0.000'})
            df.to_excel(writer, sheet_name='sheet1')
            # df2.to_excel(writer, sheet_name='sheet1', startcol=5)
            worksheet = writer.sheets['sheet1']
            worksheet.insert_image('J1', 'plot.png')
            worksheet.set_column('A:A', 15, None)
            worksheet.set_column('B:B', 15, None)
            worksheet.set_column('C:C', 15, None)
            worksheet.set_column('D:D', 15, format)
            worksheet.set_column('F:F', 15, None)
            worksheet.set_column('G:G', 25, None)
            worksheet.set_column('H:H', 15, None)
            writer.save()

    @QtCore.pyqtSlot(list)
    def printcoords(self, coordinates):
        self.coords.emit(coordinates)

    def ShowPreviewLine(self, coordinates):
        self.viewer.plot_preview(coordinates)

    def display(self, i):
        self.stack.setCurrentIndex(i)
        self.update_buttons()

    def update_from_model(self):
        '''
        while self.source_button_layout.count():
            child = self.source_button_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()


        for index, source in enumerate(self.layout.Sources):
            self.source_button_layout.addWidget(self.add_button(index, source))
        '''
        # clears ?
        while self.critical_points_layout.count():
            child = self.critical_points_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
                
        for index, critical_point in enumerate(self.model.critical_points):
            self.critical_points_layout.addWidget(self.add_critical_point_button(index, critical_point))

        while self.wall_layout.count():
            child = self.wall_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
                
        for index, wall in enumerate(self.model.walls):
            self.wall_layout.addWidget(self.add_wall_button(index, wall))

        while self.shielding_layout.count():
            child = self.shielding_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
                
        for index, shielding in self.model.shieldings.items():
            self.shielding_layout.addWidget(self.add_shielding_button(index=index, shielding=shielding))

    def wall_picker(self, list):
        thiswall = list[0]
        xdata = list[1]
        ydata = list[2]
        ind = list[3]
        index = -1
        picked_wall = None
        i = 0
        for wall in self.layout.Walls:
            vertice1 = False
            vertice2 = False
            if wall.Vertices[0] == [xdata[ind], ydata[ind]]:
                vertice1 = True
            if wall.Vertices[1] == [xdata[(ind + 1) % 2], ydata[(ind + 1) % 2]]:
                vertice2 = True
            if vertice1 == vertice2 == True:
                picked_wall = wall
                index = i
                break
            i += 1

        if picked_wall:
            widget = WallEditWidget(index=index, wall=picked_wall, parentlayout=self.layout)
            self.coords.connect(widget.set_position)
            self.edit_button_callback(widget)

    def add_button(self, index, source):
        title = str(index + 1) + ": " + source.Name
        source_edit_button = QtWidgets.QPushButton(title)
        widget = SourceEditWidget(self.layout, source)
        source_edit_button.clicked.connect(lambda: self.edit_button_callback(widget))
        self.coords.connect(widget.source_widget.set_position)
        return source_edit_button

    def add_critical_point_button(self, index, critical_point):
        title =self.viewer.critical_point_label(index) + ": " + critical_point.Name
        critical_point_button = QtWidgets.QPushButton(title)
        widget = CriticalPointEditWidget(index=index, critical_point=critical_point, parentlayout=self.layout)
        critical_point_button.clicked.connect(lambda: self.edit_button_callback(widget))
        self.coords.connect(widget.set_position)
        return critical_point_button

    def add_wall_button(self, index, wall):
        title = str(wall.Vertices) + ": " + wall.Shielding.Name
        wall_button = QtWidgets.QPushButton(title)
        widget = WallEditWidget(index=index, wall=wall, parentlayout=self.layout)
        wall_button.clicked.connect(lambda: self.edit_button_callback(widget))
        self.coords.connect(widget.set_position)
        return wall_button

    def add_shielding_button(self, index, shielding):
        title = shielding.Name
        shielding_button = QtWidgets.QPushButton(title)
        print(index)
        widget = ShieldingEditWidget(index=index, shielding=shielding, parentlayout=self.layout)
        shielding_button.clicked.connect(lambda: self.edit_button_callback(widget))
        self.wall_creation.updateShieldings()
        return shielding_button

    def plot(self):
        self.viewer.clear()
        self.viewer.plot_floorplan(self.model.floor_plan)
        self.viewer.plot_sources(self.model.sources)
        self.viewer.plot_shielding(self.model.shieldings)
        self.viewer.plot_critical_points(self.model.critical_points)
        self.viewer.update()

    def quickmap_button_callback(self):
        self.showlayout_button_callback()
        self.viewer.plot_quickmap(self.layout)
        self.viewer.update()

    def source_button_callback(self):
        self.source_buttons.setVisible(False)
        self.source_creation.setVisible(self.source_creation.isHidden())

    def source_list_button_callback(self):
        self.update_buttons()
        self.source_creation.setVisible(False)
        self.source_buttons.setVisible(self.source_buttons.isHidden())

    def edit_button_callback(self, qwidget):
        window = qwidget
        window.finished.connect(qwidget.deleteLater)
        window.finished.connect(self.showlayout_button_callback)
        window.finished.connect(self.update_buttons)
        window.show()

    def cmbox_callback(self):
        new_idx = self.cmbox.currentIndex()
        new_val = self.some_options[new_idx]
        self.statusbar.showMessage('Selected option {}: {}'.format(new_idx, new_val))

    def abort_callback(self):
        self.statusbar.showMessage('Byebye!')

    def roundtriptest(self):

        # Test roundtrip:
        test_outyaml1 = "projects/Project/layout_test1.yml"
        test_outyaml2 = "projects/Project/layout_test2.yml"
        self.layout.export_yaml(test_outyaml1)
        testlayout = Layout(self.constantfilename)
        testlayout.import_yaml(test_outyaml1)
        testlayout.export_yaml(test_outyaml2)
        with open(test_outyaml1) as f1:
            with open(test_outyaml2) as f2:
                print("Roundtriptest ok?:", f1.read() == f2.read())
        # End roundtrip test


if __name__ == "__main__":
    def main():
        app = QtWidgets.QApplication([])
        window = MainView()
        window.show()    
        app.exec_()
    
    
    main()