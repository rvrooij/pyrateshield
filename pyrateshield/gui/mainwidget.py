import os
import numpy as np
from PyQt5 import QtCore, QtGui, QtWidgets

from pyrateshield.gui import viewer
from pyrateshield.gui.layout import Layout

from pyrateshield.quickmap import dosemap

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class Canvas(QtWidgets.QWidget):
    def __init__(self, parent=None):
        QtWidgets.QWidget.__init__(self, parent)
        self.pen = QtGui.QPen(QtGui.QColor(0, 0, 0))  # set lineColor
        self.pen.setWidth(3)  # set lineWidth
        self.brush = QtGui.QBrush(QtGui.QColor(255, 255, 255, 255))  # set fillColor
        self.polygon = self.createPoly(8, 150, 0)  # polygon with n points, radius, angle of the first point
        self.image = None
        self.resize(800, 600)

        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QtGui.QPalette.Window, QtGui.QColor("orange"))
        self.setPalette(palette)

    def setpixmap(self, path):
        self.image = QtGui.QPixmap(path)
        self.resize(self.image.width(), self.image.height())

    def createPoly(self, n, r, s):
        polygon = QtGui.QPolygonF()
        w = 360 / n  # angle per step
        for i in range(n):  # add the points of polygon
            t = w * i + s
            x = r * np.cos(np.radians(t))
            y = r * np.sin(np.radians(t))
            polygon.append(QtCore.QPointF(self.width() / 2 + x, self.height() / 2 + y))

        return polygon

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        if self.image is not None:
            painter.drawPixmap(self.rect(), self.image)
        painter.setPen(self.pen)
        painter.setBrush(self.brush)
        painter.drawPolygon(self.polygon)


class RadMapperWidget(QtWidgets.QWidget):
    def __init__(self, statusbar):
        super(RadMapperWidget, self).__init__()
        self.statusbar = statusbar
        self.statusbar.showMessage('Hallo')
        self.layoutfilename = "examples/AZU - simplified/layout.yml"
        self.constantfilename = "examples/AZU - simplified/constants.yml"

        self.some_options = ["A", "B", "C"]

        ### Widgets
        self.cmbox = QtWidgets.QComboBox()
        self.cmbox.addItems(self.some_options)
        self.cmbox.setEditable(True)
        self.cmbox.lineEdit().setReadOnly(True)
        self.cmbox.lineEdit().setAlignment(QtCore.Qt.AlignCenter)
        self.cmbox.setCurrentIndex(1)
        self.cmbox.currentIndexChanged[int].connect(self.cmbox_callback)

        some_button = QtWidgets.QPushButton("Select directory")
        some_button.clicked.connect(self.choose_directory_callback)

        label = QtWidgets.QLabel("<b> Run something?</b>")
        label.setAlignment(QtCore.Qt.AlignCenter)

        self.folder_lineedit = QtWidgets.QLineEdit()
        self.folder_lineedit.setText("")

        showlayout_button = QtWidgets.QPushButton("Show radtracer layout")
        showlayout_button.clicked.connect(self.showlayout_button_callback)

        showlayout_new_button = QtWidgets.QPushButton("Show radtracer layout with classes")
        showlayout_new_button.clicked.connect(self.showlayout_new_button_callback)

        quickmap_button = QtWidgets.QPushButton("Show radtracer dosemap")
        quickmap_button.clicked.connect(self.quickmap_button_callback)

        quickmap_new_button = QtWidgets.QPushButton("Show radtracer dosemap with models")
        quickmap_new_button.clicked.connect(self.quickmap_new_button_callback)

        self.viewer = viewer.MplViewer()

        ### Layout       
        layout1 = QtWidgets.QHBoxLayout()
        layout1.addWidget(self.cmbox)
        layout1.addWidget(some_button)

        layout2 = QtWidgets.QVBoxLayout()
        layout2.addWidget(label)
        layout2.addWidget(self.folder_lineedit)
        layout2.addWidget(showlayout_button)
        layout2.addWidget(showlayout_new_button)
        layout2.addWidget(quickmap_button)
        layout2.addWidget(quickmap_new_button)
        layout2.addStretch(1)

        vbox = QtWidgets.QVBoxLayout()
        vbox.addLayout(layout1)
        vbox.addLayout(layout2)

        hbox = QtWidgets.QHBoxLayout()
        hbox.addLayout(vbox)
        hbox.addWidget(self.viewer)

        self.setLayout(hbox)

    def choose_directory_callback(self):
        self.statusbar.showMessage('Click!')
        path = str(QtWidgets.QFileDialog.getExistingDirectory(self, caption="Working Directory"))
        self.folder_lineedit.setText(path)

    def showlayout_button_callback(self):
        path = str(self.folder_lineedit.text())
        if os.path.isdir(path):
            self.statusbar.showMessage('Running {}'.format(path))
            self.show_layout(path)
        else:
            self.statusbar.showMessage('Select directory...')

    def showlayout_new_button_callback(self):
        path = str(self.folder_lineedit.text())
        if os.path.isdir(path):
            self.statusbar.showMessage('Running {}'.format(path))
            self.layout = Layout(self.layoutfilename, self.constantfilename)
            self.show_layout_new(self.layout, path)
        else:
            self.statusbar.showMessage('Select directory...')

    def quickmap_button_callback(self, bool):
        path = str(self.folder_lineedit.text())
        if os.path.isdir(path):
            self.statusbar.showMessage('Running {}'.format(path))
            self.show_dosemap(path)
        else:
            self.statusbar.showMessage('Select directory...')

    def quickmap_new_button_callback(self):
        path = str(self.folder_lineedit.text())
        if os.path.isdir(path):
            self.statusbar.showMessage('Running {}'.format(path))
            self.layout = Layout(self.layoutfilename, self.constantfilename)
            self.show_dosemap_new(self.layout, path)
        else:
            self.statusbar.showMessage('Select directory...')

    def cmbox_callback(self):
        new_idx = self.cmbox.currentIndex()
        new_val = self.some_options[new_idx]
        self.statusbar.showMessage('Selected option {}: {}'.format(new_idx, new_val))

    def abort_callback(self):
        self.statusbar.showMessage('Byebye!')

    def show_layout_new(self, layout, folder):
        floor_plan, config, barriers, shieldings, formatting, sources, dosemap_shape, origin_cm, pixelsize_cm, dosemap_spacing_cm, archer_params = dosemap.prepare_layout(
            folder)
        extent_floorplan = dosemap.get_extent(floor_plan.shape, scale=pixelsize_cm, origin=origin_cm)


        self.viewer.plot_floorplan(floor_plan, extent=extent_floorplan)
        self.viewer.plot_sources_new(layout.Sources)
        self.viewer.plot_shielding_new(layout.Walls, layout.Materials, formatting)

    def show_layout(self, folder):
        # TODO @Erik: dit moet worden gefaciliteerd door via de models:
        floor_plan, config, barriers, shieldings, formatting, sources, dosemap_shape, origin_cm, pixelsize_cm, dosemap_spacing_cm, archer_params = dosemap.prepare_layout(
            folder)

        extent_floorplan = dosemap.get_extent(floor_plan.shape, scale=pixelsize_cm, origin=origin_cm)

        self.viewer.plot_floorplan(floor_plan, extent=extent_floorplan)
        self.viewer.plot_sources(sources)
        self.viewer.plot_shielding(barriers, shieldings, formatting)

    def show_dosemap_new(self, layout, folder):
        # TODO @Erik: dit moet worden gefaciliteerd door via de models:
        floor_plan, config, barriers, shieldings, formatting, sources, dosemap_shape, origin_cm, pixelsize_cm, dosemap_spacing_cm, archer_params = dosemap.prepare_layout(
            folder)

        extent_dosemap = dosemap.get_extent(dosemap_shape, scale=dosemap_spacing_cm, origin=origin_cm)

        # Aanroepen dosemap:
        dosemap_arr = dosemap.get_dosemap_new(layout.Sources, layout.Walls, Layout.Materials, dosemap_shape, origin_cm,
                                              dosemap_spacing_cm,
                                              archer_params)

        vscale = {
            "nSV": 1e3,
            "uSv": 1,
            "mSv": 1e-3,
            "Sv": 1e-6,
        }
        scaled_dosemap = dosemap_arr * vscale[config["Display units"]]

        self.viewer.plot_dosemap(scaled_dosemap, extent_dosemap, origin_cm, dosemap_spacing_cm, config)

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
