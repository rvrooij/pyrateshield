import os
import numpy as np
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QStackedWidget, QListWidget

from pyrateshield.gui import viewer
from pyrateshield.gui.ModelEditWidgets import SourceCreationWidget, SourceEditWidget, QTabWidget, \
    CriticalPointCreationWidget, CriticalPointEditWidget
from pyrateshield.gui.layout import Layout
from pyrateshield.quickmap import dosemap


class RadMapperWidget(QtWidgets.QWidget):
    def __init__(self, statusbar):
        super(RadMapperWidget, self).__init__()
        self.statusbar = statusbar
        self.statusbar.showMessage('Hallo')
        self.layoutfilename = "examples/Project/layout.yml"
        self.constantfilename = "pyrateshield/constants.yml"
        self.layout = Layout(self.constantfilename)
        self.layout.import_yaml(self.layoutfilename)
        
        #Test roundtrip:
        test_outyaml1 = "examples/Project/layout_test1.yml"
        test_outyaml2 = "examples/Project/layout_test2.yml"
        self.layout.export_yaml(test_outyaml1)
        testlayout = Layout(self.constantfilename)
        testlayout.import_yaml(test_outyaml1)
        testlayout.export_yaml(test_outyaml2)
        with open(test_outyaml1) as f1:
            with open(test_outyaml2) as f2:
                print("Roundtriptest ok?:", f1.read() == f2.read())
        #End roundtrip test

        ### Widgets

        some_button = QtWidgets.QPushButton("Select directory")
        some_button.clicked.connect(self.choose_directory_callback)

        label = QtWidgets.QLabel("<b> Run something?</b>")
        label.setAlignment(QtCore.Qt.AlignCenter)

        self.folder_lineedit = QtWidgets.QLineEdit()
        self.folder_lineedit.setText("")

        #To make debugging easier
        self.folder_lineedit.setText("C:/Users/Jochen van Osch/isala/pyrateshield/examples/Project")

        showlayout_button = QtWidgets.QPushButton("Show layout")
        showlayout_button.clicked.connect(self.showlayout_button_callback)

        quickmap_button = QtWidgets.QPushButton("Show quickmap")
        quickmap_button.clicked.connect(self.quickmap_button_callback)

        source_button = QtWidgets.QPushButton("Voeg source toe")
        source_button.clicked.connect(self.source_button_callback)

        source_edit_button = QtWidgets.QPushButton("Pas source aan")
        source_edit_button.clicked.connect(self.source_list_button_callback)

        self.NM_creation = SourceCreationWidget(self.layout, "NM")
        self.NM_creation.done.connect(self.showlayout_button_callback)
        self.CT_creation = SourceCreationWidget(self.layout, "CT")
        self.CT_creation.done.connect(self.showlayout_button_callback)
        self.Xray_creation = SourceCreationWidget(self.layout, "Xray")
        self.Xray_creation.done.connect(self.showlayout_button_callback)
        self.source_creation = QTabWidget()

        self.source_creation.addTab(self.NM_creation, "NM")
        self.source_creation.addTab(self.CT_creation, "CT")
        self.source_creation.addTab(self.Xray_creation, "Xray")

        self.critical_point_creation = CriticalPointCreationWidget(self.layout)

        self.viewer = viewer.MplViewer()

        ### Layout       
        layout1 = QtWidgets.QHBoxLayout()
        layout1.addWidget(some_button)

        layout2 = QtWidgets.QVBoxLayout()
        layout2.addWidget(label)
        layout2.addWidget(self.folder_lineedit)
        layout2.addWidget(showlayout_button)
        layout2.addWidget(quickmap_button)
        self.source_buttons = QtWidgets.QWidget()
        self.source_button_layout = QtWidgets.QHBoxLayout(self.source_buttons)
        self.critical_point_buttons = QtWidgets.QWidget()
        self.critical_points_layout = QtWidgets.QHBoxLayout(self.critical_point_buttons)
        self.update_buttons()

        self.list = QListWidget()
        self.list.insertItem(0, 'Add Source')
        self.list.insertItem(1, 'Edit Sources')
        self.list.insertItem(2, 'Add Critical points')
        self.list.insertItem(3, 'Edit Critical points')
        self.list.currentRowChanged.connect(self.display)


        self.stack = QStackedWidget(self)

        self.stack.addWidget(self.source_creation)
        self.stack.addWidget(self.source_buttons)
        self.stack.addWidget(self.critical_point_creation)
        self.stack.addWidget(self.critical_point_buttons)

        layout2.addWidget(self.list)
        layout2.addWidget(self.stack)

        vbox = QtWidgets.QVBoxLayout()
        vbox.addLayout(layout1)
        vbox.addLayout(layout2)

        hbox = QtWidgets.QHBoxLayout()
        hbox.addLayout(vbox)
        hbox.addWidget(self.viewer)

        self.setLayout(hbox)

    def display(self, i):
        self.stack.setCurrentIndex(i)
        self.update_buttons()

    def update_buttons(self):
        while self.source_button_layout.count():
            child = self.source_button_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        for index, source in enumerate(self.layout.Sources):
            self.source_button_layout.addWidget(self.add_button(index, source))

        while self.critical_points_layout.count():
            child = self.critical_points_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        for index, critical_point in enumerate(self.layout.CriticalPoints):
            self.critical_points_layout.addWidget(self.add_critical_point_button(index, critical_point))

    def add_button(self, index, source):
            title = str(index+1)+ ": " + source.Name
            source_edit_button = QtWidgets.QPushButton(title)
            widget = SourceEditWidget(index, source, self.layout)
            source_edit_button.clicked.connect(lambda: self.edit_button_callback(widget))
            return source_edit_button

    def add_critical_point_button(self, index, critical_point):
            title = str(index+1) + ": " + critical_point.Name
            critical_point_button = QtWidgets.QPushButton(title)
            widget = CriticalPointEditWidget(index=index, critical_point=critical_point, parentlayout=self.layout)
            critical_point_button.clicked.connect(lambda: self.edit_button_callback(widget))
            return critical_point_button

    def choose_directory_callback(self):
        self.statusbar.showMessage('Click!')
        path = str(QtWidgets.QFileDialog.getExistingDirectory(self, caption="Working Directory"))
        self.folder_lineedit.setText(path)

    def showlayout_button_callback(self):
        self.viewer.clear()
        if self.layout.FloorplanFile is not None:
            self.viewer.plot_floorplan(self.layout)
        self.viewer.plot_sources(self.layout)
        self.viewer.plot_shielding(self.layout)
        self.viewer.update()

    def quickmap_button_callback(self):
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
        window.finished.connect(self.showlayout_button_callback)
        window.finished.connect(self.update_buttons)
        window.exec_()

    def cmbox_callback(self):
        new_idx = self.cmbox.currentIndex()
        new_val = self.some_options[new_idx]
        self.statusbar.showMessage('Selected option {}: {}'.format(new_idx, new_val))

    def abort_callback(self):
        self.statusbar.showMessage('Byebye!')


    def show_dosemap(self, folder):
        # TODO @Erik: dit moet worden gefaciliteerd door via de models:
        floor_plan, config, barriers, shieldings, formatting, sources, dosemap_shape, origin_cm, pixelsize_cm, dosemap_spacing_cm, archer_params = dosemap.prepare_layout(
            folder)

        extent_dosemap = dosemap.get_extent(dosemap_shape, scale=dosemap_spacing_cm, origin=origin_cm)

        # Aanroepen dosemap:
        dosemap_arr = dosemap.get_dosemap(sources, barriers, shieldings, dosemap_shape, origin_cm, dosemap_spacing_cm,
                                          archer_params)

        vscale = {
            "nSV": 1e3,
            "uSv": 1,
            "mSv": 1e-3,
            "Sv": 1e-6,
        }
        scaled_dosemap = dosemap_arr * vscale[config["Display units"]]

        self.viewer.plot_dosemap(scaled_dosemap, extent_dosemap, origin_cm, dosemap_spacing_cm, config)
