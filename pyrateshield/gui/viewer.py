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


# TODO: Axe the dpi function, otherwise it will only work with images that have this metadata
def load_image(filepath):
    """Load the png image and retrieve the pixel size from the DPI metadata"""
    img = Image.open(filepath)
    dpi = img.info['dpi'][0]
    return plt.imread(filepath), dpi


def get_extent(shape, pixelsize_cm, origin_cm):
    """ Return boundaries of the image in physical coordinates """
    extent_pixels = (0, shape[1], 0, shape[0])
    extent_cm = (extent_pixels[0]*pixelsize_cm - origin_cm[0],
                 extent_pixels[1]*pixelsize_cm - origin_cm[0],
                 extent_pixels[2]*pixelsize_cm - origin_cm[1],
                 extent_pixels[3]*pixelsize_cm - origin_cm[1])
    return extent_cm


class MplViewer(QtWidgets.QWidget):
    previewLine = None;
    coordinate = QtCore.pyqtSignal(list)
    picker = QtCore.pyqtSignal(list)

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

        self.cleared = True
        self.data = None
        self.data_max = 0
        self.data3d = None

        # # self.SampleSpace = None
        # self.DisplayUnit = "mSv"

        self.canvas = MplCanvas()
        self.canvas.mpl_connect('motion_notify_event', self.onMotion)
        self.clickevent = self.canvas.mpl_connect('button_press_event', self.onClick)

        self.canvas.mpl_connect('pick_event', lambda event: self.on_wall_pick(event))

        vbl.addLayout(hbl_top)
        vbl.addWidget(self.canvas, 1)
        self.setLayout(vbl)

        self.previewLine = self.canvas.ax.add_line(plt.Line2D([0, 0], [0, 0], visible=True))

    def clear(self):
        self.canvas.ax.cla()
        self.canvas.ax.set_axis_off()

    def update(self):
        # self.canvas.preview.cla()
        self.canvas.draw()
    
    def getDoseValue(self, coords_cm):        
        if self.data is not None:
            data_extent = self.canvas.ax.dataLim
            extent = [data_extent.x0, data_extent.x1, data_extent.y0, data_extent.y1]
            coords_ij = dosemap.grid_coords(coords_cm, extent, self.data.shape)
            return self.data[int(coords_ij[1]), int(coords_ij[0])]
        else:
            return None

    def onClick(self, event):
        if event.xdata and event.ydata:
            x = event.xdata
            y = event.ydata
            self.coordinate.emit([x, y])

    def onMotion(self, event):
        if not (event.xdata and event.ydata):
            return
        
        x = event.xdata
        y = event.ydata           
        dose = self.getDoseValue((x, y))
            
        if dose is None:
            self.cursor_coords.setText(
                '(X: %i, Y: %i)' % (x, y))
        else:
            self.cursor_coords.setText(
                '(X: %i, Y: %i) %.3g%s' % (x, y, dose, self.DisplayUnit))

    def critical_point_label(self, i):
        # Convert index to excel-like column notation: A, B, ..., Z, AA, AB, ... etc
        string = ""
        i += 1
        while i > 0:
            i, remainder = divmod(i-1, 26)
            string = chr(65 + remainder) + string
        return string

    def critical_point_data(self, critical_point):
        dose = self.getDoseValue(critical_point.Position)
        return dose * critical_point.OccupancyFactor

    def plot_floorplan(self, layout):
        floor_plan, dpi = load_image(layout.FloorplanFile)

        if layout.pixelsize_cm == 0:
            layout.pixelsize_cm = 1 #FIXME: this should be handled in the layout class

        extent_floorplan = get_extent(floor_plan.shape, layout.pixelsize_cm, layout.origin_cm)

        self.canvas.ax.imshow(floor_plan, extent=extent_floorplan)

    def plot_shielding(self, layout):
        self.canvas.mpl_disconnect('pick_event')
        for wall in layout.Walls:
            vertices_cm = np.array(wall.Vertices)
            fmt = {"color": wall.Shielding.Color, "lw": wall.Shielding.Linewidth}
            self.canvas.ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", picker=True, pickradius=5, **fmt)


    def on_wall_pick(self, event):
        thiswall = event.artist
        xdata = thiswall.get_xdata()
        ydata = thiswall.get_ydata()
        ind = event.ind

        self.picker.emit([thiswall, xdata, ydata, ind])

    # TODO: layout sources as input
    def plot_sources(self, layout):
        for i_src, source in enumerate(layout.Sources):
            t = self.canvas.ax.text(source.Position[0], source.Position[1], i_src, color='k',
                                    horizontalalignment='center', verticalalignment='center',
                                    bbox=dict(boxstyle="round", ec='k', fc='w'))

    def plot_critical_points(self, layout):
        for i_crp, critical_point in enumerate(layout.CriticalPoints):
            t = self.canvas.ax.text(critical_point.Position[0], critical_point.Position[1], 
                                    self.critical_point_label(i_crp), color='r',
                                    horizontalalignment='center', verticalalignment='center',
                                    bbox=dict(boxstyle="round", ec='k', fc='w'))

    def select_Quickmap(self):
        self.Qmap = True
        self.Pshield = False

    def select_Pyshield(self):
        self.Pshield = True
        self.Qmap = False

    def plot_quickmap(self, layout):
        if self.Qmap == True and self.Pshield == False:
            data_extent = self.canvas.ax.dataLim
            extent = [data_extent.x0, data_extent.x1, data_extent.y0, data_extent.y1]

            x0, x1, y0, y1 = extent
            gridshape = (int(layout.DoseMapGridSize * (y1-y0)/(x1-x0)), int(layout.DoseMapGridSize))

            # Aanroepen dosemap:
            dosemap_arr = dosemap.get_dosemap(layout, extent, gridshape)
            vscale = {
                "nSV": 1e3,
                "uSv": 1,
                "mSv": 1e-3,
                "Sv": 1e-6,
            }[layout.DisplayUnits]

            self.DisplayUnit = layout.DisplayUnits
            self.data = dosemap_arr * vscale

            self.plot_dosemap(self.data, extent, layout)
        elif self.Pshield == True and self.Qmap == False:
            if pyshield is None:
                msg = 'Pyshield not installed! Please install the pyshield package.'
                msgBox = QMessageBox()
                msgBox.setIcon(QMessageBox.Information)
                msgBox.setText(msg)
                msgBox.setWindowTitle("Pyshield ERROR")
                msgBox.setStandardButtons(QMessageBox.Cancel)

                returnValue = msgBox.exec()
                if returnValue == QMessageBox.Ok:
                    print('OK clicked')
            else:
                data_extent = self.canvas.ax.dataLim
                extent = [data_extent.x0, data_extent.x1, data_extent.y0, data_extent.y1]
                x0, x1, y0, y1 = extent
                gridshape = (int(layout.DoseMapGridSize * (y1 - y0) / (x1 - x0)), int(layout.DoseMapGridSize))
                dosemap_arr = pyshield.get_dosemap(layout, extent, gridshape)

                x0, x1, y0, y1 = extent

                vscale = {
                    "nSV": 1e3,
                    "uSv": 1,
                    "mSv": 1e-3,
                    "Sv": 1e-6,
                }[layout.DisplayUnits]

                self.DisplayUnit = layout.DisplayUnits
                self.data = dosemap_arr * vscale

                self.plot_dosemap(self.data, extent, layout)

    def plot_dosemap(self, data, extent, layout):
        theCM = copy.copy(get_cmap(layout.ColorMapName))
        if layout.ColorMapAlphaGradient:
            alphas = np.linspace(0, 1, theCM.N)
            theCM._init()
            theCM._lut[:len(alphas), -1] = alphas
        theCM.set_under(alpha=0)

        if layout.ColorMapAlphaLogScale:
            kwargs = {"norm": LogNorm(vmin=layout.ColorMapMin, vmax=layout.ColorMapMax)}
        else:
            kwargs = {"vmin": layout.ColorMapMin, "vmax": layout.ColorMapMax}

        self.canvas.ax.imshow(data, cmap=theCM, extent=extent, alpha=layout.ColorMapAlpha,
                              interpolation="nearest", **kwargs)  # bilinear bicubic

        levels, colors, linestyles, linewidths = list(map(list, zip(*layout.ContourLines)))
        self.canvas.ax.contour(data, extent=extent, levels=levels, colors=colors, linestyles=linestyles,
                               linewidths=linewidths, origin="upper")

    def plot_preview(self, coordinates):
        x = [coordinates[0][0], coordinates[1][0]]
        y = [coordinates[0][1], coordinates[1][1]]

        if x[0] != 0 and x[1] != 0 and y[0] != 0 and y[1] != 0:
            line = self.canvas.ax.plot(x, y, "-r")
            self.canvas.draw()
            line.pop(0).remove()

