
from PyQt5 import QtCore, QtWidgets
#from PyQt5.QtGui import QPixmap, QColor, QIcon
from PyQt5.QtWidgets import QStackedWidget, QListWidget, QScrollArea, QAction, QActionGroup, QTabWidget


from pyrateshield.gui.item_views import (EditPixelSizeView, EditShieldingView, 
                                         EditWallView, EditCriticalPointView,  
                                         EditSourceView)
from pyrateshield.gui.viewer import MplView
# from pyrateshield.gui.ModelEditWidgets import SourceManager, SourceCreationWidget, SourceEditWidget, QTabWidget, \
#     CriticalPointCreationWidget, CriticalPointEditWidget, WallCreationWidget, WallEditWidget, ScaleEditWidget, \
#     QActionGroup, QFileDialog, ShieldingCreationWidget, ShieldingEditWidget
#from pyrateshield.gui.layout import Layout
#from pyrateshield import __pkg_root__
import pandas as pd
import datetime as dt




    
    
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
        self.coords.connect(self.wall_creation.set_position)
        self.shielding_creation.done.connect(self.wall_creation.updateShieldings)
        
        self.coords.connect(self.critical_point_creation.set_position)
        



        
        
        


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


