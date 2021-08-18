from main_view import MainView
from pyrateshield.model import Model, Plotstyle
from PyQt5.QtWidgets import QApplication
import numpy as np
import copy
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
import matplotlib.pyplot as plt
from PyQt5 import QtWidgets
from pyrateshield.gui.item_controllers import EditWallsController, EditCriticalPointsController, EditSourcesNMController
from functools import partial
from pyrateshield import labels

STYLE = Plotstyle()

class MainController():
    _critical_points_controller = None
    def __init__(self, model=None, view=None):
        
        if model is None:
            model = Model()
            
            
        if view is None:
            view = MainView()
            
            
        self.model = model
        self.model.match_extent_to_floor_plan()  # enforce for now
        
        self.view = view
        self.mpl_controller = MplController(model=self.model,
                                            view=self.view.mpl_view)
        
        
        self.mpl_controller.plot()
        
        self.critical_points_controller = self.create_critical_points_controller()
        self.source_nm_controller = self.create_source_nm_controller()
        self.wall_controller = self.create_wall_controller()
        self.add_callbacks()
    
    def create_wall_controller(self):
        view = self.view.item_views[labels.WALLS]
        controller = EditWallsController(view=view, model=self.model.walls, shieldings=self.model.shieldings)
        return controller
    
    
    def create_source_nm_controller(self):
        view = self.view.item_views[labels.SOURCES_NM]
        controller = EditSourcesNMController(view=view, model=self.model.sources_nm)
        #self.view.critical_points_layout.addWidget(controller.view)
        return controller
    

    def create_critical_points_controller(self):
        view = self.view.item_views[labels.CRITICAL_POINTS]
        controller = EditCriticalPointsController(view=view, model=self.model.critical_points)
        #self.view.critical_points_layout.addWidget(controller.view)
        return controller
    


    def add_callbacks(self):
        pass
        # self.view.dose_map_button.clicked.connect(self.mpl_controller.plot_dose_map)
        # self.view.list.currentRowChanged.connect(self.display)
        
    def display(self, i):
        print(i)
        self.view.stack.setCurrentIndex(i)
        #self.update_buttons()
    
    def source_list_button_callback(self):
        self.critical_points_controller.view.show()
        
        # self.update_buttons()
        # self.source_creation.setVisible(False)
        # self.source_buttons.setVisible(self.source_buttons.isHidden())
        
    def update_buttons(self):
        '''
        while self.source_button_layout.count():
            child = self.source_button_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()


        for index, source in enumerate(self.layout.Sources):
            self.source_button_layout.addWidget(self.add_button(index, source))
        '''
        # clears ?
        while self.view.critical_points_layout.count():
            child = self.view.critical_points_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        self.create_critical_point_buttons()
        # for index, critical_point in enumerate(self.model.critical_points):
        #     self.view.critical_points_layout.addWidget(self.create_critical_point_button(index, critical_point))

        # while self.view.wall_layout.count():
        #     child = self.view.wall_layout.takeAt(0)
        #     if child.widget():
        #         child.widget().deleteLater()
                
                
        # for index, wall in enumerate(self.model.walls):
        #     self.view.wall_layout.addWidget(self.add_wall_button(index, wall))

        # while self.shielding_layout.count():
        #     child = self.shielding_layout.takeAt(0)
        #     if child.widget():
        #         child.widget().deleteLater()
                
        # for index, shielding in self.model.shieldings.items():
        #     self.shielding_layout.addWidget(self.add_shielding_button(index=index, shielding=shielding))
    
    def create_critical_point_buttons(self):
        def add_button(critical_point):
            index = self.model.critical_points.index(critical_point)
            title =self.mpl_controller.text_label(index) + ": " + critical_point.name
            button = QtWidgets.QPushButton(title)
            return button
            
        for critical_point in self.model.critical_points:
            print(critical_point)
            button = add_button(critical_point)
            button.clicked.connect(partial(self.edit_critical_point, critical_point))
            self.view.critical_points_layout.addWidget(button)
    
    def edit_critical_point(self, critical_point):
        controller = self.critical_points_controller
        
        controller.view.cancel.connect(controller.view.hide())
        controller.view.complete.connect(controller.view.hide())
        
        controller.view.show()
        
        
    

    
    def edit_button_callback(self, controller):
        pass
        
    def update_by_controller(self, controller):
        pass
        
    
    # def add_wall_button(self, index, wall):
        



class MplController():
    # previewLine = None;
    # coordinate = QtCore.pyqtSignal(list)
    # picker = QtCore.pyqtSignal(list)
    
    
    def __init__(self, view=None, model=None):
        self.view = view
        self.model = model
        
    def plot(self):
        self.plot_floor_plan()
        self.plot_critical_points()
        self.plot_sources()
        self.plot_walls()
        
    def plot_floor_plan(self):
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
    
    def plot_critical_points(self):
        for index, critical_point in enumerate(model.critical_points):
            x, y = critical_point.position
            label = self.text_label(index)
            bbox = dict(boxstyle="round", ec='k', fc='w')
            self.view.canvas.ax.text(x, y, 
                                     label, color='r',
                                     verticalalignment='center',
                                     bbox=bbox)
            
    def plot_walls(self):
        self.view.canvas.mpl_disconnect('pick_event')
        
        for wall in self.model.walls:
            shielding = self.model.get_shielding_by_name(wall.shielding)
            
            vertices_cm = np.array(wall.vertices)
            fmt = {"color": shielding.color, "lw": shielding.linewidth}
            self.view.canvas.ax.plot(vertices_cm[:, 0], vertices_cm[:, 1], "-", 
                                     picker=True, pickradius=5, **fmt)
            
    def plot_dose_map(self):
        dose_map = self.model.get_dose_map()


        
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
            
    def plot_sources(self):
        sources = model.sources_nm + model.sources_ct + model.sources_xray
        
        
        for index, source in enumerate(sources):
            x, y = source.position
            bbox = dict(boxstyle="round", ec='k', fc='w')
            
            if source in model.sources_nm:
                color = 'g'
            elif source in model.sources_ct:
                color = 'b'
            elif source in model.sources_xray:
                color = 'c'
            
            
    
            self.view.canvas.ax.text(x, y, index+1, color=color,
                                    horizontalalignment='center', 
                                    verticalalignment='center',
                                    bbox=bbox)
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
        
    # def onClick(self, event):
    #     if event.xdata and event.ydata:
    #         x = event.xdata
    #         y = event.ydata
    #         self.coordinate.emit([x, y])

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


            
        
        
        
def main(model=None):
        app = QApplication([])
        controller = MainController(model=model)
        
        window = controller.view
        window.show()    
        app.exec_()
    
if __name__ == "__main__":  
    import yaml
    with open('../test_model_in.yml') as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    main(model=model)
        
