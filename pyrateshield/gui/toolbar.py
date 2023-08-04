from PyQt5.QtWidgets import QToolBar, QAction, QMainWindow, QApplication
from PyQt5.QtCore import Qt, pyqtSignal, QPointF
import qtawesome
from PyQt5.QtGui import QIcon, QPixmap
import os
import yaml
from functools import partial
from pyrateshield.gui.mouse import Mouse
from pyrateshield import labels
from pyrateshield.model_items import Wall
from pyrateshield.dosemapper import Dosemapper
import numpy as np
import copy
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
from pyrateshield.gui.graphics_items import GraphicsContourItem, GraphicsModelItem, ZoomRect, FloorplanPixmap, Marker
import qimage2ndarray
from scipy.ndimage import zoom

def resize_array(source_array, target_shape):
    # Need faster method for painting dosemap on top of the floorplan.
    # Obtain same size by interpolation
    zoom_factors = [float(t) / s for s, t in zip(source_array.shape, target_shape)]
    resized_array = zoom(source_array, zoom_factors, order=1)
    return resized_array




class ToolbarController():
     item_to_move = None
     _zoomRect = None
     def __init__(self, view=None, model=None, parent=None):
         self.parent = parent
         self.view = view
         self.model = model
         self.graphics = self.parent.view.views[labels.CANVAS]
         
         
         self.set_callbacks()
    
     def set_callbacks(self):
         self.view.buttonClick.connect(self.toolbar_cbk)
         self.graphics.leftMouseClick.connect(self.leftClick)
         self.graphics.mouseMove.connect(self.mouseMove)
         self.graphics.mouseRelease.connect(self.mouseRelease)
        
        
     def leftClick(self, event, item):
         scene_pos = self.graphics.mapToScene(event.pos())
         if self.view.selected_tool() in (labels.SOURCES_NM,
                                          labels.SOURCES_CT,
                                          labels.SOURCES_XRAY,
                                          labels.CRITICAL_POINTS,
                                          labels.WALLS):
             
             pos_cm = self.mouse_pos_to_cm(event.pos())
             self.new_model_item(pos_cm, self.view.selected_tool())
             
             
         elif self.view.selected_tool() == self.view.ZOOM:      
                  
            self.item_to_move = ZoomRect(scene_pos)
            self.graphics.scene().addItem(self.item_to_move)
            
         elif self.view.selected_tool() == Toolbar.SELECT:
            self.item_to_move = ZoomRect(scene_pos)
            self.graphics.scene().addItem(self.item_to_move)
            
    
     def mouseMove(self, event):
         scene_pos = self.graphics.mapToScene(event.pos())
         if self.item_to_move is not None:
             if isinstance(self.item_to_move, Wall):
                 pos_cm = self.mouse_pos_to_cm(event.pos())
                 self.item_to_move.set_vertex(1, pos_cm)
             elif isinstance(self.item_to_move, ZoomRect):                 
                 self.item_to_move.setPoint(scene_pos)
      
     
     def mouseRelease(self, event):
            self.mouseMove(event)
            if self.view.selected_tool() == Toolbar.ZOOM:
                self.finishZoom()   
            elif self.view.selected_tool() == Toolbar.SELECT:
                self.finishSelect()
            self.item_to_move = None
            self.graphics.setCursor(Qt.ArrowCursor)
            
     def finishSelect(self):
         selection = self.item_to_move.rect
         # self.graphics.scene().deselectAll()
         for item in self.graphics.scene().itemsInRect(selection):
             item.setSelected(True)
         self.graphics.scene().removeItem(self.item_to_move)
         
            
     def finishZoom(self):              
        self.graphics.setZoomRect(self.item_to_move.rect)
        self.graphics.scene().removeItem(self.item_to_move)                
            
         
     def show_dosemap(self, engine):
         
         self.model.dosemap.engine = engine
         
         
         dosemap = self.parent.dosemapper.get_dosemap(self.model)
         
         
         if dosemap is not None:        
             dosemap = np.flipud(dosemap)    
             self.set_dosemap(dosemap)
             self.plot_contours()
             self.graphics.showLegend()
         else:
            print('No dosemap could be calculated. Possibly no sources defined or all sources are disabled!')
     
         
             
     def delete(self):                
        for item in self.graphics.scene().selectedItems():
             if isinstance(item, GraphicsModelItem): 
                 if isinstance(item, Marker):
                     item = item.parent_line
                 self.model.delete_item(item.model)
         
        
     def toolbar_cbk(self, item):     
         if item == Toolbar.PYSHIELD:
             self.show_dosemap(labels.PYSHIELD)
         elif item == Toolbar.RADTRACER:
             self.show_dosemap(labels.RADTRACER)
         elif item == Toolbar.RESET:
             self.graphics.resetZoom()
         elif item == labels.FLOORPLAN:
              self.graphics.refresh()
         elif item == Toolbar.DELETE:
             self.delete()
         elif item == Toolbar.ALL:
            self.graphics.scene().selectAll()
         elif item == Toolbar.CLEAR:
            self.graphics.scene().deselectAll()
         
             
             
     def refresh(self):
        self.graphics.refresh()
        
     
         
     # def move_model(self, delta):
     #    delta_cm = [self.pixelSizeCM() * delta.x(),
     #                self.pixelSizeCM() * delta.y()]
     #    self.model.shift_cm(*delta_cm)
        
     # def pan_view(self, delta):
     #     hvalue = self.graphics.horizontalScrollBar().value()
     #     vvalue = self.graphics.verticalScrollBar().value()
        
     #     hvalue -= delta.x()
     #     vvalue -= delta.y()
        
     #     self.graphics.horizontalScrollBar().setValue(int(round(hvalue)))
     #     self.graphics.verticalScrollBar().setValue(int(round(vvalue)))
       
    

     def get_cmap(self):
         cmap = copy.copy(get_cmap('jet'))
         
         alphas = np.linspace(0, 1, cmap.N)
         cmap._init()
         cmap._lut[:len(alphas), -1] = alphas            
         cmap.set_under(alpha=0)
         return cmap
     
     
     def get_dosemap_in_color(self, np_dosemap):
         scale = LogNorm(0.01, 10)
         log_dosemap = scale(np_dosemap)
         log_dosemap = np.ma.getdata(log_dosemap)
         log_dosemap[log_dosemap < 0] = 0
         log_dosemap[log_dosemap > 1] = 1
         
         shape = self.model.floorplan.image.shape
         log_dosemap = resize_array(log_dosemap, shape[0:2])
         
         cmap = self.get_cmap()
         color_dosemap = (cmap(log_dosemap) * 255)
       
         return color_dosemap
             
     def set_dosemap(self, dosemap=None):
         if dosemap is None: return
         
         self.dosemap = dosemap
         shape = self.model.floorplan.image.shape[0:2]
         self.resized_dosemap = resize_array(dosemap, shape)
         self.color_dosemap = self.get_dosemap_in_color(self.resized_dosemap)        
         qdosemap = qimage2ndarray.array2qimage(self.color_dosemap)        
         self.graphics.scene().addDosemap(QPixmap.fromImage(qdosemap))
                 
     def plot_contours(self):
         self.graphics.scene().removeContours()
         
         dosemap = self.resized_dosemap
         
         
         styles = self.model.dosemap_style.contour_lines
         
         alpha = round(self.model.dosemap_style.alpha * 255)
         alpha = min(alpha, 255)
         alpha = max(alpha, 0)
         for style in styles:
             level, line_color, line_style, line_width, enabled = style
             if not enabled: continue
             contour = GraphicsContourItem(dosemap,
                                           level=level,
                                           line_style=line_style,
                                           line_color=line_color,
                                           line_width=line_width,
                                           alpha=alpha)
             
             self.graphics.scene().addItem(contour)
             
     def mouse_pos_to_cm(self, pos):
         geometry = self.model.floorplan.geometry        
         pos = self.graphics.mapToScene(pos)
         pos_cm = geometry.pixels_to_cm([pos.x(), pos.y()])
         return pos_cm
     
     def new_model_item(self, pos_cm, item_label, interactive=True):
        # copy values of item that are currently in view to new model

     
        current_item = self.parent.controllers[item_label].item_in_view()
        
       
       

        sequence = self.model.get_attr_from_label(item_label)
        
        if current_item is None:            
            item_model = sequence.item_class()
        else:
            item_model = sequence.item_class.from_dict(current_item.to_dict()) 
        

        # get position in cm
        
        
        
        
                
        if item_label == labels.WALLS:      
            controller = self.parent.controllers[labels.SHIELDINGS]
            item_model.shielding = controller.item_in_view().name
            item_model.vertices = [pos_cm, pos_cm]
            
        else:            
            item_model.name = item_model.default_name
            item_model.position = pos_cm     
                   
        
        sequence.addItem(item_model)
        
        # Style item as selected
        
        pixel_item = self.graphics.pixel_item_for_model_item(item_model)        
        self.graphics.scene().deselectAll()
        pixel_item.setSelected(True)
        
        if interactive:                      
            if item_label == labels.WALLS:
                self.item_to_move = item_model
            else:
                pass
                # self.mouse._point_setter = pixel_item.setCenterPoint    

class Toolbar(QToolBar):
    buttonClick = pyqtSignal(str)
    # only display the buttons we need
    # EVENT_TOOLBUTTON_CLICK = 'event_toolbutton_click'
    _toolbutton_style = Qt.ToolButtonTextUnderIcon
    
    # explicit naming to easily catch events

    NEW = 'New'
    IMAGE = 'Image'
    
    SEPERATOR = 'Seperator'
    RESET = 'Reset'
    
    ZOOM = 'Zoom'
    SELECT = 'Select'
    ALL = 'All'
    CLEAR = 'Clear'
    
    
    
    DELETE = 'Del'
    SNAPSHOT = 'Snap'
    LOAD = 'Load'
    SAVE = 'Save'
    SAVE_AS = 'Save As'
    CALCULATOR = 'Calc'
    
    DOSEMAP_STYLE = 'Style'    
    ISOTOPES = 'Isotopes'
    FLOORPLAN = 'Floorplan'
    CRITICAL_POINT = 'Point'
    SOURCE_NM = 'NM'
    SOURCE_CT = 'CT'
    SOURCE_XRAY = 'Xray'
    WALL = 'Wall'
    PYSHIELD = 'pyShield'
    RADTRACER = 'Radtracer'
    
    # Use shorter names to display in GUI when clicked return the name 
    # used throughout pyrateshield
    tool_name_map = {DOSEMAP_STYLE: labels.DOSEMAP_STYLE,
                     ISOTOPES: labels.ISOTOPES,
                     FLOORPLAN: labels.FLOORPLAN,
                     CRITICAL_POINT: labels.CRITICAL_POINTS,
                     SOURCE_NM:  labels.SOURCES_NM,
                     SOURCE_CT: labels.SOURCES_CT,
                     WALL: labels.WALLS,
                     PYSHIELD: labels.PYSHIELD,
                     RADTRACER: labels.RADTRACER,
                     SOURCE_XRAY: labels.SOURCES_XRAY}

    def __init__(self):
        QToolBar.__init__(self)
      
        
        self.setToolButtonStyle(self._toolbutton_style)
        #self.setStyleSheet("border-bottom: 0px; border-top: 0px;")
        self.populate_toolbar()
        
    def get_layout(self):
        try:
            folder = os.path.split(__file__)[0]
        except:
            folder = os.getcwd()
            
        file = os.path.join(folder, 'toolbar.yml')
        return yaml.safe_load(open(file))
        
    def enable_tool(self, label, enable):
        self._actions[label].setEnabled(enable)
    
    
    def populate_toolbar(self):
        layout = self.get_layout()
        self._actions = {}
        self._checkable_tools = []
        for item in layout:
            if item[labels.LABEL] == self.SEPERATOR:
                self.addSeparator()
            else:
                icon = self.icon(item[labels.ICON])
                action = self.addAction(icon, item[labels.LABEL])
                action.setToolTip(item[labels.TOOILTIP])                
                action.setCheckable(item[labels.CHECKABLE])
                if item[labels.CHECKABLE]:
                    self._checkable_tools += [item[labels.LABEL]]
                
                cbk = partial(self.emit, item[labels.LABEL])
                action.triggered.connect(cbk)
                self._actions[item[labels.LABEL]] = action
                
                
    def icon(self, name):
        if name == 'icon':
           
            icon = QIcon('../icon.ico')
        else:
            icon = qtawesome.icon(name)
        return icon
    
    def emit(self, tool_name):

        if tool_name in self._checkable_tools:
            self.uncheck_all(except_tool=tool_name)
        else:
            self.uncheck_all()
        
        tool_name = self.tool_name_map.get(tool_name, tool_name)
            
        self.buttonClick.emit(tool_name)
        
   
    def selected_tool(self):
        for tool_name in self._checkable_tools:
            widget = self.widgetForAction(self._actions[tool_name]) 
            if widget.isChecked():
                return self.tool_name_map.get(tool_name, tool_name)
        

    def uncheck_all(self, except_tool=None):        
        for tool_name in self._checkable_tools:            
            if tool_name == except_tool:
                continue
            
            widget = self.widgetForAction(self._actions[tool_name])            
            widget.setChecked(False)

    
    
    

if __name__ == '__main__':
    app = QApplication([])
    
    
    project = '../example_projects/SmallProject/project.zip'

    
    window = QMainWindow()
    toolbar = Toolbar()
    window.addToolBar(toolbar)

    

    
    window.show()
    app.exec_()
    