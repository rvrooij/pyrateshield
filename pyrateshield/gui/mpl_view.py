import copy

import matplotlib.pyplot as plt
import numpy as np
from pyrateshield import Observable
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
from pyrateshield import Observable



# class PickHandler():
#     # Adapted from
#     # https://stackoverflow.com/questions/56015753/picking-a-single-artist-from-a-set-of-overlapping-artists-in-matplotlib

#     def __init__(self):
#         self.picked_artists = {}


#     def handler(self, event):
#         print('handler fired')
#         self.picked_artists.append(event.artist)

#     def on_pick(list_artists):
#         ## if you still want to use the artist dict for something:
#         # print([artists_dict[a] for a in list_artists])
    
#         if len(list_artists)==1:
#             print('do something to the line here')
    
#             list_artists.pop(0)## cleanup
#         elif len(list_artists)>1:### only for more than one plot item
#             zorder_list=[ a.get_zorder() for a in list_artists]
#             print('highest item has zorder {0}, is at position {1} of list_artists'.format(np.max(zorder_list),np.argmax(zorder_list)))
#             print('do something to the scatter plot here')
#             print(list(zip(zorder_list,list_artists)))
    
#             list_artists[:]=[]
#         else:
#             return

# # create axes:
# pyplot.close('all')
# fig,ax=pyplot.subplots()

# # add line:
# x      = np.arange(10)
# y      = np.random.randn(10)
# line   = ax.plot(x, y, 'b-', zorder=0)[0]

# ## insert the "line” into our artists_dict with some metadata
# #  instead of inserting zorder:line.get_zorder(), you could also 
# #  directly insert zorder:0 of course.
# artists_dict[line]={'label':'test','zorder':line.get_zorder()}

# # add points overlapping the line:
# xpoints = [2, 4, 7]
# points  = ax.plot(x[xpoints], y[xpoints], 'ro', zorder=1)[0]

# ## and we also add the scatter plot 'points'
# artists_dict[points]={'label':'scatters','zorder':points.get_zorder()}

# # set pickers:
# line.set_picker(5)
# points.set_picker(5)


# ## connect to handler function
# ax.figure.canvas.mpl_connect('pick_event', handler)
# list_artists=[]
# ## wait a bit
# timer=fig.canvas.new_timer(interval=100)
# timer.add_callback(on_pick,list_artists)
# timer.start()

# pyplot.show()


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
        self.fire(self.EVENT_POINT_CLICKED, position)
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
        
        self.fire(self.EVENT_DRAW_FINISHED, vertices)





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
            self.fire(self.LEFT_CLICK_EVENT, [x, y])
        if event.button is MouseButton.RIGHT:
            self.fire(self.RIGHT_CLICK_EVENT, [x, y])
            
    def mouse_move(self, event):
        if not event.inaxes: return
        x = event.xdata
        y = event.ydata
        self.fire(self.MOVE_EVENT, [x, y])
        
    def mouse_release(self, event):
        self.fire(self.RELEASE_EVENT)
        
        
    
    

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
       
        
    def create_layout(self):
        self.layout = QtWidgets.QGridLayout()
        self.layout.addWidget(self.canvas, 0, 0, 1, self.ncolumns)
        self.setLayout(self.layout)

    def clear(self):
        self.canvas.ax.cla()
        self.canvas.ax.set_axis_off()
        self.update()
        
    def update(self):
        # self.canvas.preview.cla()
        self.canvas.draw_idle()
    
    
    



    

    

    

