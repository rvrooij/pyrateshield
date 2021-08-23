
import numpy as np
import copy
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
import matplotlib.pyplot as plt
from pyrateshield.model import Plotstyle
from pyrateshield.model_items import Wall, CriticalPoint, SourceNM, SourceCT, SourceXray
from pyrateshield import labels

STYLE = Plotstyle()

from pyrateshield.gui.mpl_view import Mouse


            
            
class MplController():
    # previewLine = None;
    # coordinate = QtCore.pyqtSignal(list)
    # picker = QtCore.pyqtSignal(list)
    _scale_line = None
    _scale_line_formatting = {'linewidth': 2, 'color': 'yellow', 'marker': '|', 'markersize': 18, 'markerfacecolor': 'black', 'markeredgecolor': 'black'}

    _origin_point = None
    _origin_point_formatting = {'marker': '+', 'color': 'red', 'markersize': 18}

    def __init__(self, dosemapper, view=None, model=None):
        self.dosemapper = dosemapper
        self.view = view
        self.model = model
        self.mouse = Mouse(self.view.canvas)
        self.view.canvas.mpl_connect('pick_event', self.pick_event)
        
        self.model_to_mpl = {}
        self.mpl_to_model = {}
        self.pick = True
        
    @property
    def origin_point(self):
        if self._origin_point is None:
            self._origin_point = self.get_origin_point()
        return self._origin_point
            
    def get_origin_point(self):
        fm = self._origin_point_formatting
        return self.axes.plot(0, 0, **fm)[0] # origin always at 0,0
        
        
    @property
    def axes(self):
        return self.view.canvas.ax
        
    
    
    @property
    def scale_line(self):
        if self._scale_line is None:
            self._scale_line = self.get_scale_line()
        return self._scale_line
    
    def remove_scale_line(self):
        if self._scale_line is not None:
            self._scale_line.remove()
            self._scale_line = None
    
    def get_scale_line(self):
        if self.model.floor_plan.scale_vertices_pixels is None:
            self.model.floor_plan.scale_vertices_pixels = [[0, 0], [0, 0]]
            
        vv = self.model.floor_plan.scale_vertices_cm
        
        line = self.axes.plot([vv[0][0], vv[1][0]], [vv[0][1], vv[1][1]],
                              **self._scale_line_formatting)[0]
            
            
        return line
        
    def plot(self):
        self.plot_floor_plan()
        
        items = self.model.sources_ct + self.model.sources_nm\
            +self.model.sources_xray + self.model.walls \
                + self.model.critical_points
        
        for item in items:
            self.new_item(item, draw=False)
        
        origin = self.model.floor_plan.origin_cm
        if origin[0] != 0 or origin[1] != 0:
            self._origin_point = self.get_origin_point()
            
        if self.model.floor_plan.pixel_size_method == labels.MEASURED:
            self._scale_line = self.get_scale_line()
        else:
            self.remove_scale_line()
                
        self.view.update()

            
    def new_item(self, item, draw=True):
        if isinstance(item, Wall):
            mpl_object = self.plot_wall(item)
        elif isinstance(item, SourceNM):
            mpl_object =self.plot_source(item, color='g')
        elif isinstance(item, SourceCT):
            mpl_object =self.plot_source(item, color='b')
        elif isinstance(item, SourceXray):
            mpl_object =self.plot_source(item, color='r')
        elif isinstance(item, CriticalPoint):
            mpl_object =self.plot_critical_point(item)
            
        self.model_to_mpl[item] = mpl_object
        self.mpl_to_model[mpl_object] = item
        if draw:
            self.view.update()
            
    def delete_item(self, item):
        print('deleting')
        self.mpl_to_model.pop(self.model_to_mpl[item])
        self.model_to_mpl.pop(item).remove()
        
        self.view.update()
    
    def update_item(self, item):
        print("updating")
        if isinstance(item, Wall):
            # color of shielding, linewidth, line style and position can change dynamically
            self.update_wall(item, self.model_to_mpl[item])
        if isinstance(item, (SourceCT, SourceXray, SourceNM, CriticalPoint)):
            # just change position, nothing else will change
            mpl = self.model_to_mpl[item]
            mpl.set_position(item.position)
            
        self.view.update()
            
    def update_wall(self, model, mpl):
        shielding = self.model.get_shielding_by_name(model.shielding)
            
        if shielding is None:
            fm = {'color': 'k', 'linewidth': 3, 'linestyle': '--'}
        else:
            fm = {"color": shielding.color, "lw": shielding.linewidth,
                  'linestyle': '-'}
        
        fm['xdata'] = (model.vertices[0][0], model.vertices[1][0])
        fm['ydata'] = (model.vertices[0][1], model.vertices[1][1])
        
        mpl.update(fm)


    def pick_event(self, event):
        print('Pick!', self.pick)
        
        if self.pick is False:
            return

        if event.artist not in self.mpl_to_model.keys():
            raise ValueError
        else:
            print('Emmitting!')
            self.view.pick.emit(self.mpl_to_model[event.artist])
        
    def refresh(self):
        print('redraw')
        self.view.clear()
        self.plot()
        self.view.update()
        
    

        
    def plot_floor_plan(self):
        print(f'Shape: {self.model.floor_plan.image.shape}')
        self.view.canvas.ax.imshow(self.model.floor_plan.image, 
                                   extent=self.model.floor_plan.extent)
        
    @staticmethod
    def text_label(index):
        # Convert index to excel-like column notation: A, B, ..., Z, AA, AB, ... etc
        string = ""
        index += 1
        while index > 0:
            index, remainder = divmod(index-1, 26)
            string = chr(65 + remainder) + string
        return string
    
    def plot_critical_point(self, critical_point):
        index = self.model.critical_points.index(critical_point) + 1

        x, y = critical_point.position
        label = self.text_label(index)
        bbox = dict(boxstyle="round", ec='k', fc='w')
        text = self.view.canvas.ax.text(x, y, 
                                        label, color='r',
                                        verticalalignment='center',
                                        picker=True,
                                        bbox=bbox)
        return text
            
    def plot_wall(self, wall):
        shielding = self.model.get_shielding_by_name(wall.shielding)
            
        if shielding is None:
            fm = {'color': 'k', 'linewidth': 3, 'linestyle': '--'}
        else:
            fm = {"color": shielding.color, "lw": shielding.linewidth}
        
        vertices_cm = np.array(wall.vertices)

        
        
        line = self.view.canvas.ax.plot(vertices_cm[:, 0], 
                                        vertices_cm[:, 1], "-", 
                                        picker=True, 
                                        pickradius=5, **fm)
        return line[0]

    def plot_source(self, source, color = 'k', index=0):
        if isinstance(source, SourceNM):
            index = self.model.sources_nm.index(source)
        elif isinstance(source, SourceCT):
            index = self.model.sources_ct.index(source)
        elif isinstance(source, SourceXray):
            index = self.model.sources_xray.index(source)
            
        x, y = source.position
        bbox = dict(boxstyle="round", ec='k', fc='w')
    
        text = self.view.canvas.ax.text(x, y, index+1, color=color,
                                        horizontalalignment='center', 
                                        verticalalignment='center',
                                        picker=True,
                                        bbox=bbox)
        return text
   
    def show_dose_map(self):
        dose_map = self.dosemapper.get_dosemap(self.model)    
        #dose_map = self.model.get_dose_map()

        
        extent = self.model.dose_map.extent
        
        cmap = copy.copy(get_cmap(STYLE.ColorMapName))
        
        if STYLE.ColorMapAlphaGradient:
            alphas = np.linspace(0, 1, cmap.N)
            cmap._init()
            cmap._lut[:len(alphas), -1] = alphas
        cmap.set_under(alpha=0)

        if STYLE.ColorMapAlphaLogScale:
            kwargs = {"norm": LogNorm(vmin=STYLE.ColorMapMin, vmax=STYLE.ColorMapMax)}
        else:
            kwargs = {"vmin": STYLE.ColorMapMin, "vmax": STYLE.ColorMapMax}

        self.view.canvas.ax.imshow(dose_map, cmap=cmap, extent=extent, alpha=STYLE.ColorMapAlpha,
                              interpolation="bilinear", **kwargs)  # nearest bilinear bicubic

        levels, colors, linestyles, linewidths = list(map(list, zip(*STYLE.ContourLines)))
        CS = self.view.canvas.ax.contour(dose_map, extent=extent, levels=levels, 
                                    colors=colors, linestyles=linestyles,
                                linewidths=linewidths, origin="upper")
        
        h,_ = CS.legend_elements()
        leg = self.view.canvas.ax.legend(h, levels, handlelength=3, 
                                          title="Contours [mSv]", 
                                          framealpha=0.5)
        self.view.canvas.ax.add_artist(leg)
        self.view.update()
        
            
    # def plot_quickmap(self, layout):
    #     data_extent = self.canvas.ax.dataLim
    #     extent = [data_extent.x0, data_extent.x1, data_extent.y0, data_extent.y1]

    #         x0, x1, y0, y1 = extent
    #         gridshape = (int(layout.DoseMapGridSize * (y1-y0)/(x1-x0)), int(layout.DoseMapGridSize))

    #         # Aanroepen dosemap:
    #         dosemap_arr = dosemap.get_dosemap(layout, extent, gridshape)
    #         vscale = {
    #             "nSV": 1e3,
    #             "uSv": 1,
    #             "mSv": 1e-3,
    #             "Sv": 1e-6,
    #         }[layout.DisplayUnits]

    #         self.DisplayUnit = layout.DisplayUnits
    #         self.data = dosemap_arr * vscale

    #         self.plot_dosemap(self.data, extent, layout)
            

        # self.cleared = True
        # self.data = None
        # self.data_max = 0
        # self.data3d = None
        # self.canvas.mpl_connect('motion_notify_event', self.onMotion)
        # self.clickevent = self.canvas.mpl_connect('button_press_event', self.onClick)

        # self.canvas.mpl_connect('pick_event', lambda event: self.on_wall_pick(event))
        # self.previewLine = self.canvas.ax.add_line(plt.Line2D([0, 0], [0, 0], visible=True))
        
    # def getDoseValue(self, coords_cm):        
    #     if self.data is not None:
    #         data_extent = self.canvas.ax.dataLim
    #         extent = [data_extent.x0, data_extent.x1, data_extent.y0, data_extent.y1]
    #         coords_ji = dosemap.grid_coords(coords_cm, extent, self.data.shape)
    #         return self.data[int(coords_ji[0]), int(coords_ji[1])]
    #     else:
    #         return None
        


    # def onMotion(self, event):
    #     if not (event.xdata and event.ydata):
    #         return
        
    #     x = event.xdata
    #     y = event.ydata           
    #     dose = self.getDoseValue((x, y))
            
    #     if dose is None:
    #         self.cursor_coords.setText(
    #             '(X: %i, Y: %i)' % (x, y))
    #     else:
    #         self.cursor_coords.setText(
    #             '(X: %i, Y: %i) %.3g%s' % (x, y, dose, self.DisplayUnit))

    # def critical_point_data(self, critical_point):
    #     dose = self.getDoseValue(critical_point.Position)
    #     return dose * critical_point.OccupancyFactor




    # def on_wall_pick(self, event):
    #     thiswall = event.artist
    #     xdata = thiswall.get_xdata()
    #     ydata = thiswall.get_ydata()
    #     ind = event.ind

    #     self.picker.emit([thiswall, xdata, ydata, ind])

    # # TODO: layout sources as input



            
    # def select_Quickmap(self):
    #     self.Qmap = True
    #     self.Pshield = False

    # def select_Pyshield(self):
    #     self.Pshield = True
    #     self.Qmap = False

    # 
    #     elif self.Pshield == True and self.Qmap == False:
    #         if pyshield is None:
    #             msg = 'Pyshield not installed! Please install the pyshield package.'
    #             msgBox = QMessageBox()
    #             msgBox.setIcon(QMessageBox.Information)
    #             msgBox.setText(msg)
    #             msgBox.setWindowTitle("Pyshield ERROR")
    #             msgBox.setStandardButtons(QMessageBox.Cancel)

    #             returnValue = msgBox.exec()
    #             if returnValue == QMessageBox.Ok:
    #                 print('OK clicked')
    #         else:
    #             data_extent = self.canvas.ax.dataLim
    #             extent = [data_extent.x0, data_extent.x1, data_extent.y0, data_extent.y1]
    #             x0, x1, y0, y1 = extent
    #             gridshape = (int(layout.DoseMapGridSize * (y1 - y0) / (x1 - x0)), int(layout.DoseMapGridSize))
    #             dosemap_arr = pyshield.get_dosemap(layout, extent, gridshape)

    #             x0, x1, y0, y1 = extent

    #             vscale = {
    #                 "nSV": 1e3,
    #                 "uSv": 1,
    #                 "mSv": 1e-3,
    #                 "Sv": 1e-6,
    #             }[layout.DisplayUnits]

    #             self.DisplayUnit = layout.DisplayUnits
    #             self.data = dosemap_arr * vscale

    #             self.plot_dosemap(self.data, extent, layout)


    

    # def plot_preview(self, coordinates):
    #     x = [coordinates[0][0], coordinates[1][0]]
    #     y = [coordinates[0][1], coordinates[1][1]]

    #     if x[0] != 0 and x[1] != 0 and y[0] != 0 and y[1] != 0:
    #         line = self.canvas.ax.plot(x, y, "-r")
    #         self.canvas.draw()
    #         line.pop(0).remove()


            
        
        
