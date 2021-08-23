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
from matplotlib.backend_bases import MouseButton
from PyQt5.QtCore import pyqtSignal
from pyrateshield.model_items import ModelItem


class PointClicker(QtWidgets.QWidget):
    ready_for_click = pyqtSignal()
    point_selected = pyqtSignal(list)
    
    def __init__(self, mpl_controller=None):
        super().__init__()
        self.mpl_controller = mpl_controller
        self.connector = self.mpl_controller.mouse.left_click.connect(self.get_position)
        self.mpl_controller.pick = False
        self.ready_for_click.emit()

    def get_position(self, position):
        self.mpl_controller.pick = True
        self.point_selected.emit(position)
        self.mpl_controller.mouse.left_click.disconnect()

class LineDrawer(QtWidgets.QWidget):
    ready_for_draw = pyqtSignal()
    draw_start = pyqtSignal(list)
    draw_update = pyqtSignal(list)
    draw_finished = pyqtSignal(list)
    
    line_format = {'color': 'black', 'linewidth': 2, 'linestyle': '--'}
    def __init__(self, mpl_controller=None, line=None):
        super().__init__()
        self.mpl_controller = mpl_controller
        self.connector = self.mpl_controller.mouse.left_click.connect(self.start_draw)
        self._line = line
        self.mpl_controller.pick = False
        self.ready_for_draw.emit()

    @property
    def line(self):
        if self._line is None:
            fm = self.line_format
            self._line = self.mpl_controller.view.canvas.ax.plot(0, 0, **fm)[0]
                                                             
        return self._line
    
    def start_draw(self, position):
        
        
        self.draw_start.emit(position)
        
        newx = [position[0]]*2
        newy = [position[1]]*2
        self.line.set_xdata(newx)
        self.line.set_ydata(newy)
        self.line.set_visible(True)
        self.mpl_controller.view.update()
            
        self.mpl_controller.mouse.move.connect(self.draw)
        self.mpl_controller.mouse.release.connect(self.finished_draw)
        
        
    def draw(self, position):
        newx = [self.line.get_xdata()[0], position[0]]
        
        newy = [self.line.get_ydata()[0], position[1]]
        
        self.vertices = [[newx[0], newy[0]], [newx[1], newy[1]]]
                      
        self.line.set_xdata(newx)
        self.line.set_ydata(newy)
        
        self.mpl_controller.view.update()
        self.draw_update.emit(self.vertices)
        
    
    def finished_draw(self):
        self.mpl_controller.mouse.move.disconnect()
        self.mpl_controller.mouse.release.disconnect()
        self.mpl_controller.mouse.left_click.disconnect()
        
        newx = self.line.get_xdata()
        newy = self.line.get_ydata()
        
        self.vertices = [[newx[0], newy[0]], [newx[1], newy[1]]]
        self.mpl_controller.pick = True
        self.draw_finished.emit(self.vertices)


class Mouse(QtWidgets.QWidget):
    left_click = QtCore.pyqtSignal(list)
    right_clik = QtCore.pyqtSignal(list)
    move = QtCore.pyqtSignal(list)
    release = QtCore.pyqtSignal()
    
    
    def __init__(self, canvas):
        super().__init__()
        self.canvas = canvas
        
        self.canvas.mpl_connect('button_press_event', self.mouse_click)
        self.canvas.mpl_connect('button_release_event', self.mouse_release)
        self.canvas.mpl_connect('motion_notify_event', self.mouse_move)
        
    def mouse_click(self, event):
        print('click')
        if not event.inaxes: return
        x = event.xdata
        y = event.ydata
        
        if event.button is MouseButton.LEFT:
            self.left_click.emit([x, y])
        if event.button is MouseButton.RIGHT:
            self.right_click.emit([x, y])
            
    def mouse_move(self, event):
        if not event.inaxes: return
        x = event.xdata
        y = event.ydata
        self.move.emit([x, y])
        
    def mouse_release(self, event):
        self.release.emit()
        
        
    
    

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
    pick = pyqtSignal(ModelItem)

    def __init__(self, parent=None):
        QtWidgets.QWidget.__init__(self, parent)
        vbl = QtWidgets.QVBoxLayout()
        #hbl_top = QtWidgets.QHBoxLayout()

        #self.cursor_coords = QtWidgets.QLabel()
        #self.cursor_coords.setAlignment(QtCore.Qt.AlignCenter)
        #self.cursor_coords.setMinimumWidth(100)

        #hbl_top.addWidget(self.cursor_coords)
        # hbl_bottom = QtWidgets.QHBoxLayout()

        

        # # self.SampleSpace = None
        # self.DisplayUnit = "mSv"

        self.canvas = MplCanvas()
        


        
        vbl.addWidget(self.canvas)
        self.setLayout(vbl)

        

    def clear(self):
        self.canvas.ax.cla()
        self.canvas.ax.set_axis_off()
        self.update()
        
    def update(self):
        # self.canvas.preview.cla()
        self.canvas.draw_idle()
    
    
    



    

    

    

