import copy

import matplotlib.pyplot as plt
import numpy as np
from pyrateshield import Observable
from PIL import Image
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtWidgets import QMessageBox
from matplotlib.backends.backend_qt5agg \
    import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from matplotlib.figure import Figure
from matplotlib.backend_bases import MouseButton
from matplotlib.ticker import AutoMinorLocator, MultipleLocator
from PyQt5.QtCore import pyqtSignal
from pyrateshield.model_items import ModelItem
from pyrateshield import Observable


class PointClicker(Observable):
    EVENT_POINT_CLICKED = 'event_point_clicked'

    def __init__(self, mpl_controller=None):
        super().__init__()
        self.mpl_controller = mpl_controller
        mouse = self.mpl_controller.mouse
        mouse.connect(self, mouse.LEFT_CLICK_EVENT, self.get_position)
        self.mpl_controller.pick = False

    def get_position(self, position):
        self.mpl_controller.pick = True
        self.emit(self.EVENT_POINT_CLICKED, position)
        self.mpl_controller.mouse.disconnect(self)

class LineDrawer(Observable):
    EVENT_DRAW_FINISHED = 'event_ready_for_draw' 
    line_format = {'color': 'black', 'linewidth': 2, 'linestyle': '--'}
    
    def __init__(self, mpl_controller=None, line=None, wait_for_click=True):
        super().__init__()
        self.mpl_controller = mpl_controller
        
        self.mouse = self.mpl_controller.mouse
        if wait_for_click:
            self.mouse.connect(self, self.mouse.LEFT_CLICK_EVENT, self.start_draw)
        else:
            self.mouse.connect(self, self.mouse.MOVE_EVENT, self.draw)
            self.mouse.connect(self, self.mouse.RELEASE_EVENT, self.finished_draw)
        
       
        
        self._line = line
        self.line.set_visible(True)
        self.mpl_controller.pick = False
        

    @property
    def line(self):
        if self._line is None:
            fm = self.line_format
            self._line = self.mpl_controller.view.canvas.ax.plot(0, 0, **fm)[0]
                                                             
        return self._line
    
    def start_draw(self, position):
        
        newx = [position[0]]*2
        newy = [position[1]]*2
        self.line.set_xdata(newx)
        self.line.set_ydata(newy)
        self.line.set_visible(True)
        self.mpl_controller.draw()
            
        self.mouse.connect(self, self.mouse.MOVE_EVENT, self.draw)
        self.mouse.connect(self, self.mouse.RELEASE_EVENT, self.finished_draw)
        
        
    def draw(self, position):
        newx = [self.line.get_xdata()[0], position[0]]
        
        newy = [self.line.get_ydata()[0], position[1]]
        
        self.vertices = [[newx[0], newy[0]], [newx[1], newy[1]]]
                      
        self.line.set_xdata(newx)
        self.line.set_ydata(newy)
        
        self.mpl_controller.draw()
    
    
    def finished_draw(self, event_data):
        self.mouse.disconnect(self)
        
        newx = self.line.get_xdata()
        newy = self.line.get_ydata()
        
        vertices = [[newx[0], newy[0]], [newx[1], newy[1]]]
        self.mpl_controller.pick = True
        
        self.emit(self.EVENT_DRAW_FINISHED, vertices)





class Mouse(Observable):
    LEFT_CLICK_EVENT = 'left_click_event'
    RIGHT_CLICK_EVENT = 'right_click_event'
    MOVE_EVENT = 'move_event'
    RELEASE_EVENT = 'release_event'
   
    def __init__(self, canvas):
        super().__init__()
        self.canvas = canvas
        self.inaxes = False
        self.infigure = False
        self.canvas.mpl_connect('button_press_event', self.mouse_click)
        self.canvas.mpl_connect('button_release_event', self.mouse_release)
        self.canvas.mpl_connect('motion_notify_event', self.mouse_move)
        self.canvas.mpl_connect('axes_enter_event', self.enter_axes)
        self.canvas.mpl_connect('axes_leave_event', self.leave_axes)
        self.canvas.mpl_connect('figure_enter_event', self.enter_figure)
        self.canvas.mpl_connect('figure_leave_event', self.leave_figure)
        
 
    def enter_figure(self, event_data=None):
        print('Enter figure!')
        self.infigure = True
        
    def leave_figure(self, event_data=None):
        print('Keaving figure!')
        self.infigure = False
        self.inaxes = False
        
        
    def enter_axes(self, event_data=None):
        print('Entering')
        self.inaxes = True
        self.infigure = True
        
    def leave_axes(self, event_data=None):
        print('Leaving')
        self.inaxes = False
    
    def mouse_click(self, event):

        if not event.inaxes: return
        x = event.xdata
        y = event.ydata
        
        if event.button is MouseButton.LEFT:
            self.emit(self.LEFT_CLICK_EVENT, [x, y])
        if event.button is MouseButton.RIGHT:
            self.emit(self.RIGHT_CLICK_EVENT, [x, y])
            
    def mouse_move(self, event):
        if not event.inaxes: return
        x = event.xdata
        y = event.ydata
        self.emit(self.MOVE_EVENT, [x, y])
        
    def mouse_release(self, event):
        self.emit(self.RELEASE_EVENT)
        
        
class NavigationToolbar2QT(NavigationToolbar2QT):
    # only display the buttons we need
    NavigationToolbar2QT.toolitems = (
        ('Home', 'Reset original view', 'home', 'home'), 
        #('Back', 'Back to previous view', 'back', 'back'), 
        #('Forward', 'Forward to next view', 'forward', 'forward'), 
        #(None, None, None, None), 
        ('Pan', 'Left button pans, Right button zooms\nx/y fixes axis, CTRL fixes aspect', 'move', 'pan'), 
        ('Zoom', 'Zoom to rectangle\nx/y fixes axis, CTRL fixes aspect', 'zoom_to_rect', 'zoom'), 
        #('Subplots', 'Configure subplots', 'subplots', 'configure_subplots'), 
        #(None, None, None, None), 
        ('Save', 'Save the figure', 'filesave', 'save_figure'),
    )
    

class MplCanvas(FigureCanvasQTAgg):
    """Class to represent the FigureCanvas widget"""
    

    def __init__(self):
        # setup Matplotlib Figure and Axis

        self.fig = Figure()
        self.fig.set_facecolor('0.8')
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        
        # self.preview = self.fig.add_axes([0, 0, 1, 1])
        # self.preview.set_axis_off()
        # initialization of the canvas
        FigureCanvasQTAgg.__init__(self, self.fig)
        # we define the widget as expandable
        FigureCanvasQTAgg.setSizePolicy(self,
                                   QtWidgets.QSizePolicy.Expanding,
                                   QtWidgets.QSizePolicy.Expanding)
        # notify the system of updated policy
        FigureCanvasQTAgg.updateGeometry(self)
        
class MplView(QtWidgets.QWidget):
    _dosemap_image = None
    _floorplan_image = None
    pick = pyqtSignal(ModelItem)
    
    def __init__(self, parent=None):
        super().__init__()
        self.create_widgets()
        self.create_layout()

    @property
    def ncolumns(self):
        return 1
    
    def create_widgets(self):
        self.canvas = MplCanvas()
        self.toolbar = NavigationToolbar2QT(self.canvas, self)
        
    def create_layout(self):
        self.layout = QtWidgets.QGridLayout()
        self.layout.addWidget(self.canvas, 0, 0, 1, self.ncolumns)
        self.layout.addWidget(self.toolbar, 1, 0, 1, self.ncolumns)
        self.setLayout(self.layout)

    def clear(self):
        ax = self.canvas.ax
        ax.cla()
        
        ax.xaxis.set_ticks_position('none')
        ax.yaxis.set_ticks_position('none')
        ax.xaxis.set_ticklabels([])
        ax.yaxis.set_ticklabels([])
        
        ax.xaxis.set_major_locator(MultipleLocator(100))
        ax.yaxis.set_major_locator(MultipleLocator(100))
        
        ax.xaxis.set_minor_locator(AutoMinorLocator(5))
        ax.yaxis.set_minor_locator(AutoMinorLocator(5))

        ax.grid(which='major', linestyle=":", color="gray", alpha=0.3)
        ax.grid(which='minor', linestyle=":", color="gray", alpha=0.1)

        self.update()
        
    def update(self):
        # self.canvas.preview.cla()
        self.canvas.draw_idle()
    
    
    



    

    

    

