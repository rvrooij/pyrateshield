import time
import numpy as np
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from pyrateshield.model import Plotstyle
from pyrateshield.model_items import Wall
from pyrateshield.gui.mpl_items_controller import MplItemsController


DOSEMAP_STYLE = Plotstyle()


from pyrateshield.gui.mpl_view import Mouse

from pyrateshield import Logger


LOG_LEVEL = Logger.LEVEL_DEBUG
    
        
    

            
            
class MplController(Logger):
    # previewLine = None;
    # coordinate = QtCore.pyqtSignal(list)
    # picker = QtCore.pyqtSignal(list)
    _dosemap_image = None
    _floorplan_image = None
    
    _scale_line = None
    _origin_point = None
    
    _model = None
    

    def __init__(self, dosemapper=None, view=None, model=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        self.dosemapper = dosemapper
        self.view = view
        self.mouse = Mouse(self.view.canvas)
        self.mpl_items = MplItemsController(model=model, 
                                            axes=self.axes, 
                                            mouse=self.mouse)
        self.model = model
        
        
        
    
        
    
        self.pick = True
        
        self.set_callbacks()
        

        
        
    def pick_event(self, event):
        self.logger.debug('Initiate picking!')
        if self.pick is False:
            self.logger.debug('Picking disabled!')
            return
        
        # disable picking while running code. Picking is enabled when mouse
        # button is released. Prevent multiple pick events on overlapping
        # objects at the same time
        
        self._pick = self.pick # store
        self.pick = False # disable picking while running code below
        
    
        self._pick_data = event # debug purpuses
        
        mpl_item = event.artist
   
        if mpl_item not in self.mpl_items.wall_markers:
            if isinstance(self.mpl_items.selected_item, Wall):
                mouse_position = [event.mouseevent.x, event.mouseevent.y]
                mpl_item = self.override_pick(mpl_item, mouse_position)
                
        if mpl_item in self.mpl_items.wall_markers:
            self.logger.debug('Wall marker picked!')
            self.mpl_items.select_wall_marker(mpl_item)
            model_item = self.mpl_items.selected_item
            
        else:
            model_item = self.mpl_items.mpl_to_model(mpl_item)
            self.logger.debug(f'Item picked {type(model_item)}!')
        
            self.mpl_items.select_item(model_item)
        
        self.view.pick.emit(model_item)
        
        self.mouse.connect(self, self.mouse.RELEASE_EVENT, self.mouse_release)
                
                
                
    def override_pick(self, mpl_item, mouse_position):
        self.logger.debug('Start Hack!')
        # HACK INTO the picker system here
        # If a wall alreadey selected and mouse positions smaller than
        # pick radius away from the wall vertices then override the 
        # selected item to the wall marker
        
        pickradius = self.mpl_items.wall_markers[0].get_pickradius()
        
        self.logger.debug('Pickradius: %s', str(pickradius))
        
        # note x, y and pickradius are in points
        x , y = mouse_position
        
        self.logger.debug('Mouse pos: %s', str([x, y]))
        
        distance = []
        for marker in self.mpl_items.wall_markers:
            # transform marker position to position in points
            mx, my = self.axes.transData.transform(marker.get_data())
           
            # calculate distance
            d = np.sqrt((x- mx)**2 + (y - my)**2)
    
            if d <= pickradius:
                distance += [d]
            else:
                distance += [float('Inf')]
        
        if min(distance) < pickradius:
            self.logger.debug('Override MPL picked object!')
            index = distance.index(min(distance))
            mpl_item = self.mpl_items.wall_markers[index]
            
        return mpl_item
                    
    
        
        
    def mouse_release(self):
        self.pick = self._pick
        
        
    def set_callbacks(self):
        # button callbacks
        button = self.view.buttons[self.view.dosemap_button_label]
        button.clicked.connect(self.show_dosemap)
        
        button = self.view.buttons[self.view.refresh_button_label]
        button.clicked.connect(self.refresh)
        
        self.axes.figure.canvas.mpl_connect('pick_event', self.pick_event)
        
    @property
    def dosemap_image(self):
        if self._dosemap_image is None:
            self._dosemap_image = self.axes.imshow(((0,0), (0,0)))
        return self._dosemap_image
    
    @property
    def floorplan_image(self):
        if self._floorplan_image is None:
            self._floorplan_image = self.axes.imshow(((0,0), (0,0)))
        return self._floorplan_image
        
    @property
    def model(self):
        return self._model
    
    @model.setter
    def model(self, model):
        self._model = model
        self.clear()
        
    def clear(self):
        self.view.clear()
        self.mpl_items.reset()
        self._dosemap_image = None
        self._floorplan_image = None
    
    @property
    def axes(self):
        return self.view.canvas.ax

    def plot(self):
        print('plotting!')
        self.plot_floorplan()
        
        self.mpl_items.plot()
        
        # items = self.model.sources_ct + self.model.sources_nm\
        #     +self.model.sources_xray + self.model.walls \
        #         + self.model.critical_points
        
        # for item in items:
        #     self.new_item(item, draw=False)
        
        # self._origin_point = self.get_origin_point()
            
        # if self.model.floorplan.pixel_size_method == labels.MEASURED:
        #     self._scale_line = self.get_scale_line()
        # else:
        #     self.remove_scale_line()
                
        
            
        
    def refresh(self):
        self.clear()
        self.plot()
        
    def plot_floorplan(self):
        self.floorplan_image.set_data(self.model.floorplan.image)
        self.floorplan_image.set_extent(self.model.floorplan.extent)
        self.view.update()
        
        
        
    
    def plot_dosemap(self, dosemap):
        
        extent = self.model.dosemap.extent
        self.dosemap_image.set_data(dosemap)
        self.dosemap_image.set_extent(extent)
        
        clines = list(map(list, zip(*DOSEMAP_STYLE.ContourLines)))
        
        levels, colors, linestyles, linewidths = clines
        CS = self.view.canvas.ax.contour(dosemap, extent=extent, levels=levels, 
                                    colors=colors, linestyles=linestyles,
                                    linewidths=linewidths, origin="upper")
        
        h,_ = CS.legend_elements()
        
        leg = self.view.canvas.ax.legend(h, levels, handlelength=3, 
                                          title="Contours [mSv]", 
                                          framealpha=0.5)
        
        self.view.canvas.ax.add_artist(leg)
        self.view.update()
       
        
        
    def style_dosemap(self):
        mpl_im = self.dosemap_image
        
        cmap = get_cmap(DOSEMAP_STYLE.ColorMapName)
        if DOSEMAP_STYLE.ColorMapAlphaGradient:
            alphas = np.linspace(0, 1, cmap.N)
            cmap._init()
            cmap._lut[:len(alphas), -1] = alphas
            
        cmap.set_under(alpha=0)
        
        mpl_im.set_cmap(cmap)
        mpl_im.set_alpha(DOSEMAP_STYLE.ColorMapAlpha)
        mpl_im.set_clim([DOSEMAP_STYLE.ColorMapMin, DOSEMAP_STYLE.ColorMapMax])
        mpl_im.set_norm(LogNorm(vmin=DOSEMAP_STYLE.ColorMapMin, 
                                vmax=DOSEMAP_STYLE.ColorMapMax))
        
        self.view.update()
   
    def get_dosemap(self):
        
        
        # when no sources are defined prevent crash by doing nothing
        if (len(self.model.sources_ct) + len(self.model.sources_nm)\
            + len(self.model.sources_xray)) == 0:
            return
        
        start = time.time()
        dosemap = self.dosemapper.get_dosemap(self.model)   
        end = time.time()
        
        exec_time = round(end-start, 2)
        print(f'Dosemap calculated in {exec_time}s')
        return dosemap
        
        
    def show_dosemap(self):
        dosemap = self.get_dosemap()
        self.plot_dosemap(dosemap)
        self.style_dosemap()

        
        
        

            
            
        
        
