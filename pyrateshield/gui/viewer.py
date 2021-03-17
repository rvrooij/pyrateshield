import copy

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from PyQt5 import QtCore, QtWidgets
from matplotlib.backends.backend_qt5agg \
    import FigureCanvasQTAgg as FigureCanvas
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from matplotlib.figure import Figure

from pyrateshield.quickmap import dosemap


class MplCanvas(FigureCanvas):
    """Class to represent the FigureCanvas widget"""

    def __init__(self):
        # setup Matplotlib Figure and Axis
        self.fig = Figure()
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_axis_off()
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


def get_extent(shape, scale, origin):
    """ Return boundaries of the image in physical coordinates """
    extent_pix = (0, shape[1], 0, shape[0])
    extent_cm = (extent_pix[0] * scale - origin[0],
                 extent_pix[1] * scale - origin[0],
                 extent_pix[2] * scale - origin[1],
                 extent_pix[3] * scale - origin[1])
    return extent_cm


class MplViewer(QtWidgets.QWidget):
    coordinate = QtCore.pyqtSignal(list)
    picker = QtCore.pyqtSignal(list)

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
        # self.canvas.mpl_connect('motion_notify_event', self.onMotion)
        self.clickevent = self.canvas.mpl_connect('button_press_event', self.onClick)

        self.canvas.mpl_connect('pick_event', lambda event: self.on_wall_pick(event))

        vbl.addLayout(hbl_top)
        vbl.addWidget(self.canvas, 1)
        self.setLayout(vbl)

    def clear(self):
        self.canvas.ax.cla()
        self.canvas.ax.set_axis_off()

    def update(self):
        self.canvas.draw()

    def onClick(self, event):
        if event.xdata and event.ydata:
            x = event.xdata
            y = event.ydata
            self.coordinate.emit([x, y])

    def onMotion(self, event):
        if event.xdata and event.ydata:
            x = int(event.xdata)
            y = int(event.ydata)
            # if self.data is None:
            self.cursor_coords.setText(
                '(X: %i,Y: %i)' % (x, y))
            # else:
            #     adjusted_x = int(x / self.SampleSpace)
            #     adjusted_y = int(y / self.SampleSpace)
            #     try:
            #         self.cursor_coords.setText(
            #             '(%i,%i) %.6g%s' % (x + 1, y + 1, self.data[adjusted_y][adjusted_x], self.DisplayUnit))
            #         # self.cursor_coords.setText('(%i,%i) %.3f'%(x+1, y+1, self.data[y, x]))
            #     except IndexError:
            #         pass

    def critical_point_data(self, critical_point):
        return 1
        adjusted_x = int(critical_point.Position[0] / self.SampleSpace)
        adjusted_y = int(critical_point.Position[1] / self.SampleSpace)
        return self.data[adjusted_y][adjusted_x] * critical_point.OccupancyFactor

    def plot_floorplan(self, layout):
        floor_plan, dpi = load_image(layout.FloorplanFile)

        origin_cm = layout.origin_cm  # 2 element vector in cm defining the origin
        if layout.pixelsize_cm is 0:
            layout.pixelsize_cm = 100

        extent_floorplan = get_extent(floor_plan.shape, scale=layout.pixelsize_cm, origin=origin_cm)

        self.canvas.ax.imshow(floor_plan, extent=extent_floorplan)

    def plot_shielding(self, layout):
        self.canvas.mpl_disconnect('pick_event')
        for wall in layout.Walls:
            vertices_cm = np.array(wall.Vertices)
            fmt = {"color": wall.Shielding.Color, "lw": wall.Shielding.Linewidth}
            self.canvas.ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", picker=5, **fmt)

    def on_wall_pick(self, event):
        thiswall = event.artist
        xdata = thiswall.get_xdata()
        ydata = thiswall.get_ydata()
        ind = event.ind

        self.picker.emit([thiswall, xdata, ydata, ind])

    # TODO: layout sources as input
    def plot_sources(self, layout):
        i_src = 0
        for source in layout.Sources:
            i_src += 1
            t = self.canvas.ax.text(source.Position[0], source.Position[1], i_src, color='k',
                                    horizontalalignment='center', verticalalignment='center',
                                    bbox=dict(boxstyle="round", ec='k', fc='w'))

    def plot_critical_points(self, layout):

        # Does not function above 2756. This probably is never relevant.
        def int_to_letter(integ):
            alphabet = list('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
            modulo = integ % 52
            div = int((integ - 1) / 52)
            if div > 0:
                return alphabet[div - 1] + alphabet[modulo - 1]
            else:
                return alphabet[modulo - 1]

        i_crp = 0
        for critical_point in layout.CriticalPoints:
            i_crp += 1
            t = self.canvas.ax.text(critical_point.Position[0], critical_point.Position[1], int_to_letter(i_crp),
                                    color='r',
                                    horizontalalignment='center', verticalalignment='center',
                                    bbox=dict(boxstyle="round", ec='k', fc='w'))

    def plot_quickmap(self, layout):
        floorplan_extent = self.canvas.ax.dataLim
        
        extent = [floorplan_extent.x0, floorplan_extent.x1, floorplan_extent.y0, floorplan_extent.y1]

        self.SampleSpace = layout.SampleSpacing

        width = (floorplan_extent.x1 - floorplan_extent.x0) / layout.SampleSpacing
        height = (floorplan_extent.y1 - floorplan_extent.y0) / layout.SampleSpacing
        dosemap_shape = np.ceil([height, width]).astype(int)

        extent_dosemap = get_extent(dosemap_shape, scale=layout.SampleSpacing, origin=layout.origin_cm)

        # Aanroepen dosemap:
        dosemap_arr = dosemap.get_dosemap(layout, extent)
        vscale = {
            "nSV": 1e3,
            "uSv": 1,
            "mSv": 1e-3,
            "Sv": 1e-6,
        }[layout.DisplayUnits]
        scaled_dosemap = dosemap_arr * vscale
        self.data = scaled_dosemap
        self.DisplayUnit = layout.DisplayUnits

        self.plot_dosemap(scaled_dosemap, extent, layout)

    def plot_dosemap(self, dose_map, extent, layout):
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

        self.canvas.ax.imshow(dose_map, cmap=theCM, extent=extent, alpha=layout.ColorMapAlpha,
                              interpolation="bilinear", **kwargs)  # bicubic

        #levels, colors, linestyles, linewidths = list(map(list, zip(*layout.ContourLines)))
        #self.canvas.ax.contour(dose_map, extent=extent, levels=levels, colors=colors, linestyles=linestyles,
        #                       linewidths=linewidths)
