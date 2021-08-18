import copy

import matplotlib.pyplot as plt
import numpy as np

from PIL import Image
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtWidgets import QMessageBox
from matplotlib.backends.backend_qt5agg \
    import FigureCanvasQTAgg as FigureCanvas
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from matplotlib.figure import Figure

from pyrateshield.quickmap import dosemap

try:
    import pyshield
except ImportError:
    pyshield = None

class MplCanvas(FigureCanvas):
    """Class to represent the FigureCanvas widget"""

    def __init__(self):
        # setup Matplotlib Figure and Axis
        self.fig = Figure()
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_axis_off()
        # self.preview = self.fig.add_axes([0, 0, 1, 1])
        # self.preview.set_axis_off()
        # initialization of the canvas
        FigureCanvas.__init__(self, self.fig)
        # we define the widget as expandable
        FigureCanvas.setSizePolicy(self,
                                   QtWidgets.QSizePolicy.Expanding,
                                   QtWidgets.QSizePolicy.Expanding)
        # notify the system of updated policy
        FigureCanvas.updateGeometry(self)
        
class MplView(QtWidgets.QWidget):
    
    Qmap = True
    Pshield = False
    

    def __init__(self, parent=None):
        QtWidgets.QWidget.__init__(self, parent)
        vbl = QtWidgets.QVBoxLayout()
        hbl_top = QtWidgets.QHBoxLayout()

        self.cursor_coords = QtWidgets.QLabel()
        self.cursor_coords.setAlignment(QtCore.Qt.AlignCenter)
        self.cursor_coords.setMinimumWidth(100)

        hbl_top.addWidget(self.cursor_coords)
        # hbl_bottom = QtWidgets.QHBoxLayout()

        

        # # self.SampleSpace = None
        # self.DisplayUnit = "mSv"

        self.canvas = MplCanvas()
        


        vbl.addLayout(hbl_top)
        vbl.addWidget(self.canvas, 1)
        self.setLayout(vbl)

        

    def clear(self):
        self.canvas.ax.cla()
        self.canvas.ax.set_axis_off()

    def update(self):
        # self.canvas.preview.cla()
        self.canvas.draw()
    
    
    



    

    

    

