import os
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtWidgets import QStackedWidget, QListWidget, QScrollArea, QAction

from pyrateshield.gui import viewer
from pyrateshield.gui.ModelEditWidgets import SourceManager, SourceCreationWidget, SourceEditWidget, QTabWidget, \
    CriticalPointCreationWidget, CriticalPointEditWidget, WallCreationWidget, WallEditWidget, ScaleEditWidget, \
    QActionGroup, QFileDialog, ShieldingCreationWidget, ShieldingEditWidget
from pyrateshield.gui.layout import Layout
from pyrateshield import __pkg_root__
import pandas as pd
import datetime as dt


class RadMapperWidget(QtWidgets.QMainWindow):
    back = QtCore.pyqtSignal()
    coords = QtCore.pyqtSignal(list)

    def __init__(self, filepath, statusbar):
        super(RadMapperWidget, self).__init__()
        self.show()
        self.statusbar = statusbar
        self.statusbar.showMessage('Welcome to pyrateshield')
        self.layoutfilename = filepath + "/layout.yml"
        self.constantfilename =os.path.join(__pkg_root__,  "constants.yml")
        self.layout = Layout(self.constantfilename)
        self.layout.import_yaml(self.layoutfilename)

        self.critical_point_dialog = QtWidgets.QMessageBox()
        self.critical_point_dialog.setWindowTitle("Critical Point Info Log")

        self.viewer = viewer.MplViewer()
        self.viewer.coordinate.connect(self.printcoords)
        self.viewer.picker.connect(self.wall_picker)

        menubar = self.menuBar()
        file_menu = menubar.addMenu('&File')
        option_menu = menubar.addMenu('&Options')

        exit_action = QAction('Return to Menu', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.setStatusTip('Return')
        exit_action.triggered.connect(self.return_to_menu_button_callback)
        file_menu.addAction(exit_action)

        saveAct = QAction('Save project', self)
        saveAct.setShortcut('Ctrl+S')
        saveAct.setStatusTip('Save project')
        saveAct.triggered.connect(self.save_to_yaml_button_callback)
        file_menu.addAction(saveAct)

        critPoint_Report = QAction('Export critical points report', self)
        critPoint_Report.setStatusTip('Generate and save the rapport for the critical points')
        critPoint_Report.triggered.connect(self.export_critical_points)
        file_menu.addAction(critPoint_Report)

        edit_pixelsize_action = QAction('Change pixelsize', self)
        edit_pixelsize_action.setShortcut('Ctrl+M')
        edit_pixelsize_action.setStatusTip('Measure pixelsize')
        edit_pixelsize_action.triggered.connect(self.change_pixelsize)
        option_menu.addAction(edit_pixelsize_action)

        quickmap_button = QtWidgets.QPushButton("View Dosemap")
        quickmap_button.clicked.connect(self.quickmap_button_callback)
        engine_menu = option_menu.addMenu('Calculation engines')

        select_quickmap_action = QAction('Use QuickMap', self)
        select_pyshield_action = QAction('Use Pyshield', self)

        select_quickmap_action.setCheckable(True)
        select_pyshield_action.setCheckable(True)

        select_quickmap_action.setStatusTip('Use Quickmap for the calculations')
        select_pyshield_action.setStatusTip('Use Pyshield for the calculations')

        select_pyshield_action.triggered.connect(self.select_pyshield_callback)
        select_quickmap_action.triggered.connect(self.select_quickmap_callback)

        engine_menu.addAction(select_quickmap_action)
        engine_menu.addAction(select_pyshield_action)

        action_group_engine = QActionGroup(self)

        action_group_engine.addAction(select_pyshield_action)
        action_group_engine.addAction(select_quickmap_action)

        dosemap_button = QtWidgets.QPushButton("View Dosemap")
        dosemap_button.clicked.connect(self.quickmap_button_callback)

        source_button = QtWidgets.QPushButton("Add source")
        source_button.clicked.connect(self.source_button_callback)

        source_edit_button = QtWidgets.QPushButton("Edit source")
        source_edit_button.clicked.connect(self.source_list_button_callback)

        self.source_manager = SourceManager(self.layout, self.coords, parent=self)
        self.source_manager.state_changed.connect(self.showlayout_button_callback)

        self.NM_creation = SourceCreationWidget(self.layout, "NM")
        self.NM_creation.done.connect(self.source_manager.update_source_list)
        self.NM_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.NM_creation.source_widget.set_position)
        self.CT_creation = SourceCreationWidget(self.layout, "CT")
        self.CT_creation.done.connect(self.source_manager.update_source_list)
        self.CT_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.CT_creation.source_widget.set_position)
        self.Xray_creation = SourceCreationWidget(self.layout, "Xray")
        self.Xray_creation.done.connect(self.source_manager.update_source_list)
        self.Xray_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.Xray_creation.source_widget.set_position)
        self.source_creation = QTabWidget()

        self.source_creation.addTab(self.NM_creation, "NM")
        self.source_creation.addTab(self.CT_creation, "CT")
        self.source_creation.addTab(self.Xray_creation, "Xray")

        self.critical_point_creation = CriticalPointCreationWidget(self.layout)
        self.critical_point_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.critical_point_creation.set_position)

        self.wall_creation = WallCreationWidget(self.layout)
        self.wall_creation.done.connect(self.showlayout_button_callback)
        self.coords.connect(self.wall_creation.set_position)

        self.shielding_creation = ShieldingCreationWidget(self.layout)
        self.shielding_creation.done.connect(self.wall_creation.updateShieldings)

        self.viewer = viewer.MplViewer()
        self.viewer.coordinate.connect(self.printcoords)
        self.viewer.picker.connect(self.wall_picker)

        '''
        QtWidgets.QGroupBox("Pick a source to edit")
        self.source_button_layout = QtWidgets.QVBoxLayout(self.source_buttons)
        self.scroll_source_buttons = QScrollArea()
        self.scroll_source_buttons.setWidget(self.source_buttons)
        self.scroll_source_buttons.setWidgetResizable(True)
        self.scroll_source_buttons.setFixedHeight(400)
        '''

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
        self.update_buttons()

        self.list = QListWidget()
        self.list.insertItem(0, 'Add Source')
        self.list.insertItem(1, 'Edit Sources')
        self.list.insertItem(2, 'Add Critical points')
        self.list.insertItem(3, 'Edit Critical points')
        self.list.insertItem(4, 'Add wall')
        self.list.insertItem(5, 'Edit Wall')
        self.list.insertItem(6, 'Add shielding')
        self.list.insertItem(7, 'Edit shielding')
        self.list.currentRowChanged.connect(self.display)

        self.pixelsize = ScaleEditWidget(self.layout)
        self.pixelsize.PreviewCoords.connect(self.ShowPreviewLine)
        self.pixelsize.triggerShowlayout.connect(self.showlayout_button_callback)
        if self.layout.pixelsize_cm == 0:
            self.pixelsize.show()
        self.coords.connect(self.pixelsize.set_position)

        self.stack = QStackedWidget(self)

        self.stack.addWidget(self.source_creation)
        self.stack.addWidget(self.source_manager)
        self.stack.addWidget(self.critical_point_creation)
        self.stack.addWidget(self.scroll_critical_point)
        self.stack.addWidget(self.wall_creation)
        self.stack.addWidget(self.scroll_wall_buttons)
        self.stack.addWidget(self.shielding_creation)
        self.stack.addWidget(self.scroll_shielding_buttons)


        leftside = QtWidgets.QWidget()

        layout2 = QtWidgets.QVBoxLayout(leftside)
        layout2.addWidget(quickmap_button)

        layout2.addWidget(self.list)
        layout2.addWidget(self.stack)

        hbox = QtWidgets.QSplitter()
        hbox.addWidget(leftside)
        hbox.addWidget(self.viewer)

        self.setCentralWidget(hbox)

        self.showlayout_button_callback()

    def select_pyshield_callback(self):
        self.viewer.select_Pyshield()
        self.statusbar.showMessage('Pyshield is now used for the calculations')

    def select_quickmap_callback(self):
        self.viewer.select_Quickmap()
        self.statusbar.showMessage('Quickmap is now used for the calculations')
    def change_pixelsize(self):
        self.pixelsize.show()
        self.pixelsize.editPixelSizeCheck = True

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
            crit_points = {'Name': [],
                           'occupancy factor': [],
                           'Dosis [' + self.layout.DisplayUnits + ']': []}
            for critical_point in self.layout.CriticalPoints:
                crit_points['Name'].append(critical_point.Name)
                crit_points['occupancy factor'].append(critical_point.OccupancyFactor)
                crit_points['Dosis [' + self.layout.DisplayUnits + ']'].append(self.viewer.critical_point_data(critical_point))

            df = pd.DataFrame(crit_points)
            #save object into excel
            writer = pd.ExcelWriter(path + '/CriticalPointsReport' + dt.datetime.now().strftime("%H%M%S") + '.xlsx', engine='xlsxwriter')
            workbook = writer.book
            format = workbook.add_format({'num_format': '#,##0.000'})
            df.to_excel(writer, sheet_name='sheet1')
            worksheet = writer.sheets['sheet1']
            worksheet.insert_image('I1', 'plot.png')
            worksheet.set_column('A:A', 15, None)
            worksheet.set_column('B:B', 15, None)
            worksheet.set_column('C:C', 15, None)
            worksheet.set_column('D:D', 15, format)
            writer.save()
    @QtCore.pyqtSlot(list)
    def printcoords(self, coordinates):
        self.coords.emit(coordinates)

    def ShowPreviewLine(self, coordinates):
        self.viewer.plot_preview(coordinates)

    def display(self, i):
        self.stack.setCurrentIndex(i)
        self.update_buttons()

    def update_buttons(self):
        '''
        while self.source_button_layout.count():
            child = self.source_button_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()


        for index, source in enumerate(self.layout.Sources):
            self.source_button_layout.addWidget(self.add_button(index, source))
        '''

        while self.critical_points_layout.count():
            child = self.critical_points_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        for index, critical_point in enumerate(self.layout.CriticalPoints):
            self.critical_points_layout.addWidget(self.add_critical_point_button(index, critical_point))

        while self.wall_layout.count():
            child = self.wall_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        for index, wall in enumerate(self.layout.Walls):
            self.wall_layout.addWidget(self.add_wall_button(index, wall))

        while self.shielding_layout.count():
            child = self.shielding_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        for index, shielding in self.layout.Shieldings.items():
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
        widget = ShieldingEditWidget(index=index, shielding=shielding, parentlayout=self.layout)
        shielding_button.clicked.connect(lambda: self.edit_button_callback(widget))
        return shielding_button

    def showlayout_button_callback(self):
        self.viewer.clear()
        if self.layout.FloorplanFile is not None:
            self.viewer.plot_floorplan(self.layout)
        self.viewer.plot_sources(self.layout)
        self.viewer.plot_shielding(self.layout)
        self.viewer.plot_critical_points(self.layout)
        self.viewer.update()

    def quickmap_button_callback(self):
        self.showlayout_button_callback()
        self.viewer.plot_quickmap(self.layout)
        self.viewer.update()
        self.create_critical_point_dialog()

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

    def create_critical_point_dialog(self):
        label_contents = ""
        for critical_point in self.layout.CriticalPoints:
            label_contents += (
                        critical_point.Name + " has an occupancy factor of " + str(critical_point.OccupancyFactor) +
                        " and a value of " + str(self.viewer.critical_point_data(critical_point)) +
                        " " + self.layout.DisplayUnits + "\n")

        self.critical_point_dialog.setText(label_contents)
        self.critical_point_dialog.show()

        # TODO: DetailedText: These sources affect it, so far from these sources, it goes through these walls before it hits.
        # TODO: Give this type of information in the backend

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
