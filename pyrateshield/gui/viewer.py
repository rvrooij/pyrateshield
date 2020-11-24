from PyQt5 import QtCore, QtWidgets

from matplotlib.backends.backend_qt5agg \
    import FigureCanvasQTAgg as FigureCanvas

from matplotlib.figure import Figure
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from pyrateshield.gui.models import ISource, RadioactiveMaterial, Xray, CT

import numpy as np
import copy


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


class MplViewer(QtWidgets.QWidget):
    def __init__(self, parent=None):
        QtWidgets.QWidget.__init__(self, parent)
        vbl = QtWidgets.QVBoxLayout()
        hbl_top = QtWidgets.QHBoxLayout()
        hbl_bottom = QtWidgets.QHBoxLayout()

        self.cleared = True
        self.data = None
        self.data_max = 0
        self.data3d = None

        self.hold_cb = QtWidgets.QCheckBox('Hold', self)
        self.hold_cb.setChecked(True)

        self.vmax_label = QtWidgets.QLabel("0")
        self.vmax_label.setMinimumWidth(50)
        self.vmax_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal, self)
        self.vmax_slider.valueChanged.connect(self.setVmax)
        self.vmax_slider.setMaximum(100.0)

        self.cmap_cmbox = QtWidgets.QComboBox()
        self.cmap_cmbox.addItems(('jet', 'hot'))
        self.cmap_cmbox.activated[str].connect(self.setCmap)

        self.cursor_coords = QtWidgets.QLabel()
        self.cursor_coords.setAlignment(QtCore.Qt.AlignCenter)
        self.cursor_coords.setMinimumWidth(100)

        #hbl_top.addWidget(self.hold_cb)
        #hbl_top.addWidget(self.vmax_label)
        #hbl_top.addWidget(self.vmax_slider)
        #hbl_top.addWidget(self.cmap_cmbox)
        #hbl_top.addWidget(self.cursor_coords)

        self.canvas = MplCanvas()
        self.canvas.mpl_connect('motion_notify_event', self.onMotion)

        self.slice_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal, self)
        self.slice_slider.valueChanged.connect(self.setSlice)
        self.slice_label = QtWidgets.QLabel("0")
        self.slice_label.setMinimumWidth(50)

        self.roll_axis_button = QtWidgets.QPushButton("Roll")

        self.make_mip_button = QtWidgets.QPushButton("MIP")

        #hbl_bottom.addWidget(self.slice_label)
        #hbl_bottom.addWidget(self.slice_slider)
       # hbl_bottom.addWidget(self.roll_axis_button)
       # hbl_bottom.addWidget(self.make_mip_button)

        self.setLayout(vbl)
        #vbl.addLayout(hbl_top)
        vbl.addWidget(self.canvas)
        #vbl.addLayout(hbl_bottom)

    def setSlice(self, e):
        if self.data3d is not None:
            self.show(self.data3d[self.slice_slider.value()])
            self.slice_label.setText(str(self.slice_slider.value()))

    def sliderToPixelValue(self, slidervalue):
        return self.data_max * slidervalue / self.vmax_slider.maximum()

    def pixelValueToSlider(self, pixelvalue):
        return int(self.vmax_slider.maximum() * min(1, pixelvalue / self.data_max))

    def setVmax(self, e):
        try:
            pixelvalue = self.sliderToPixelValue(self.vmax_slider.value())
            self.vmax_label.setText("%.5g" % pixelvalue)
            self.image.set_clim(vmax=pixelvalue)
            self.canvas.draw_idle()
        except AttributeError:
            pass

    def setCmap(self, cmap):
        try:
            self.image.set_cmap(cmap=str(cmap))
            self.canvas.draw_idle()
        except AttributeError:
            pass

    def plot_floorplan(self, floor_plan, **kwargs):
        self.canvas.ax.imshow(floor_plan, **kwargs)
        self.canvas.draw()

    def plot_shielding(self, barriers, shieldings, formatting):
        for barrier in barriers:
            vertices_cm = np.array(barrier["Vertices"])
            fmt = formatting["Shieldings"][barrier["Shielding"]]
            self.canvas.ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", **fmt)
        self.canvas.draw()

    def plot_shielding_new(self, barriers, shieldings, formatting):
        for barrier in barriers:
            vertices_cm = np.array(barrier.Vertices)
            fmt = formatting["Shieldings"][barrier.Material]
            self.canvas.ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", **fmt)
        self.canvas.draw()

    def plot_sources(self, sources):
        i_src = 0
        for modality, sourcelist in sources.items():
            for source in sourcelist:
                i_src += 1
                t = self.canvas.ax.text(source["x [cm]"], source["y [cm]"], i_src, color='k',
                                        horizontalalignment='center', verticalalignment='center',
                                        bbox=dict(boxstyle="round", ec='k', fc='w'))
        self.canvas.draw()

    def plot_sources_new(self, sources):
        i_src = 0
        for source in sources:
            print(source)
            print(source.Location)
            i_src += 1
            t = self.canvas.ax.text(source.Location[0], source.Location[1], i_src, color='k',
                                    horizontalalignment='center', verticalalignment='center',
                                    bbox=dict(boxstyle="round", ec='k', fc='w'))
        self.canvas.draw()

    def plot_dosemap(self, dose_map, extent, origin_cm, dosemap_spacing_cm, config, **kwargs):

        theCM = copy.copy(get_cmap(str(self.cmap_cmbox.currentText())))
        if config["Colormap alpha gradient"]:
            alphas = np.linspace(0, 1, theCM.N)
            theCM._init()
            theCM._lut[:len(alphas), -1] = alphas
        theCM.set_under(alpha=0)

        if config["Colormap log scale"]:
            kwargs = {"norm": LogNorm(vmin=config["Colormap min"], vmax=config["Colormap max"])}
        else:
            kwargs = {"vmin": config["Colormap min"], "vmax": config["Colormap max"]}

        self.canvas.ax.imshow(dose_map, cmap=theCM, extent=extent, alpha=config["Colormap alpha"],
                              interpolation="bilinear", origin="lower", **kwargs)  # bicubic

        levels, colors, linestyles, linewidths = list(map(list, zip(*config["Contour lines"])))
        self.canvas.ax.contour(dose_map, extent=extent, levels=levels, colors=colors, linestyles=linestyles,
                               linewidths=linewidths, origin='lower')

        self.canvas.draw()

    def show_dosemap(self, data):
        self.vmax_slider.valueChanged.disconnect()

        self.data = data

        vmax = self.data_max
        if self.hold_cb.isChecked():
            try:
                vmax = self.image.get_clim()[1]
            except AttributeError:
                pass
        else:
            vmax = self.data.max()
            if vmax > 0:
                self.vmax_slider.setValue(self.pixelValueToSlider(vmax))
            else:
                self.vmax_slider.setValue(0)

        self.vmax_label.setText("%.5g" % vmax)

        cmap = str(self.cmap_cmbox.currentText())

        if not self.cleared:
            self.canvas.ax.cla()
            self.canvas.ax.set_axis_off()
            self.cleared = True

        self.image = self.canvas.ax.matshow(data, vmin=0, vmax=vmax, interpolation='nearest', cmap=cmap)
        # self.image = self.canvas.ax.matshow(data, vmin=0, vmax=vmax, interpolation='bicubic', cmap=cmap)
        self.canvas.draw()
        self.cleared = False

        self.vmax_slider.valueChanged.connect(self.setVmax)

    def onMotion(self, event):
        if event.xdata and event.ydata and self.data is not None:
            x = int(event.xdata + 0.5)
            y = int(event.ydata + 0.5)
            try:
                self.cursor_coords.setText('(%i,%i) %.6g' % (x + 1, y + 1, self.data[y, x]))
                # self.cursor_coords.setText('(%i,%i) %.3f'%(x+1, y+1, self.data[y, x]))
            except IndexError:
                pass
