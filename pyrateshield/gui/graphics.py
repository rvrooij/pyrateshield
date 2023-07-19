from PyQt5.QtWidgets import  QGraphicsEllipseItem, QGraphicsPathItem, QGraphicsPolygonItem, QGraphicsPixmapItem, QToolBar, QPushButton, QWidget, QHBoxLayout, QApplication, QGraphicsPolygonItem, QMainWindow, QGraphicsScene, QGraphicsView, QGraphicsLineItem
from PyQt5.QtGui import QPen, QPainterPath , QIcon,  QPainter, QMouseEvent, QTransform, QPolygonF, QBrush, QColor, QPixmap, QImage
from PyQt5.QtCore import Qt, QPointF, QPoint, QSize, pyqtSignal, QRectF, QRect, QSizeF, QLineF
from pyrateshield.floorplan_and_dosemap import MeasuredGeometry
from functools import partial
import imageio
import numpy as np
import math
from pyrateshield.model import Model
from pyrateshield.modelitem import ModelItem
from pyrateshield.dosemapper import Dosemapper
import matplotlib.pyplot as plt
import qimage2ndarray
from scipy.ndimage import zoom
from skimage.measure import find_contours
from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
import copy
from pyrateshield import labels
import os
import qtawesome

from pyrateshield.gui.toolbar import Toolbar   
from pyrateshield.model_items import Wall, SourceNM, SourceCT, SourceXray, CriticalPoint
import traceback, inspect, yaml

LINE_WIDTH = 'line_width'
LINE_COLOR = 'line_color'
FACE_COLOR = 'face_color'
RADIUS = 'radius'
MARKER_COLOR = 'marker_face_color'

MARKER_SIZE = 'marker_size'
    

class Marker(QGraphicsPolygonItem):
    pass

def resize_array(source_array, target_shape):
    # Need faster method for painting dosemap on top of the floorplan.
    # Obtain same size by interpolation
    zoom_factors = [float(t) / s for s, t in zip(source_array.shape, target_shape)]
    resized_array = zoom(source_array, zoom_factors, order=1)
    return resized_array

class PixelObject():
    _highlighted = False
    _selected = False
    def __init__(self, pixel_size_cm=1, scale_size=1):
        self._scale_size = scale_size
        self._pixel_size_cm = pixel_size_cm
    
    def setScaleSize(self, scale_size):
   
        self._scale_size = scale_size
        self.scaleSizeUpdate()
        
    def setVisible(self, visible):                            
        self.updateZValue()
        if not visible:
            self._highlighted = False
            self._selected = False
            
    def isVisible(self):
        return self.zValue() >= 0
    
    def scale_size(self):
        return self._scale_size
    
    def scaleSizeUpdate(self):
        pass
        
    def pixelSizeCM(self):
        return self._pixel_size_cm
    
    def setPixelSizeCM(self, pixel_size_cm):
        self._pixel_size_cm = pixel_size_cm
        self.scaleSizeUpdate()
        
    def cm_to_pixel_point(self, value):
        return QPointF(*[vi/self.pixelSizeCM() for vi in value])
    
    def pixel_point_to_cm(self, point):
        return [point.x()*self.pixelSizeCM(), point.y()*self.pixelSizeCM()]
    
    def highlighted(self):
        return self._highlighted
    
    def setHighLighted(self, highlighted):  
        if highlighted is not self.highlighted():                        
            self._highlighted = highlighted
            self.updateZValue()            
            self.updateStyle()
            
    def updateZValue(self):
        if not self.isVisible():
            self.setZValue(-10)
        elif self.selected():
            self.setZValue(20)
        elif self.highlighted():
            self.setZValue(10)
        else:
            self.setZValue(0)
            
                        
    def selected(self):
        return self._selected
            
    def selectItem(self, selected):
        
        if selected != self.selected():
  
            self._selected = selected
            self.updateZValue()            
            self.updateStyle()
                
    def updateStyle(self):
        pass
            
class GraphicsPoint(QGraphicsEllipseItem, PixelObject):
    _scale = 1
    __pen = None
    __brush = None
    _point = None
    _style = {RADIUS: 10,
              FACE_COLOR: [0, 255, 0],
              LINE_COLOR: [0, 255, 0],
              LINE_WIDTH: 0}
    
    _highlight_style = {RADIUS: 50,
                  FACE_COLOR: [0, 255, 0],
                  LINE_COLOR: [0, 255, 0],
                  LINE_WIDTH: 0}
    
    _select_style = {RADIUS: 50,
                  FACE_COLOR: [0, 255, 0],
                  LINE_COLOR: [0, 255, 0],
                  LINE_WIDTH: 0}
    
    _highlighted = False
    
    def __init__(self, point_model=None, pixel_size_cm=1, scale_size=1):  
        
        self.point_model = point_model        
       
        PixelObject.__init__(self, pixel_size_cm=pixel_size_cm, scale_size=scale_size)
        # Weird behaviour, QGraphicsEllipseItem calls also constructor 
        # PixelObject and passes pixel_size_cm on
        QGraphicsEllipseItem.__init__(self, self.drawRect(), 
                                      pixel_size_cm=pixel_size_cm,
                                      scale_size=scale_size)
        
       
        self.setPen(self._pen())
        self.setBrush(self._brush())    
        self.setAcceptHoverEvents(True)
        self.point_model.update_event.connect(self.point_model_updated)
        
        
    def point_model_updated(self, event_data):
        src, label, old_value, value = event_data
        if label == labels.POSITION:
            self.setRect(self.drawRect())
            
    def topLeft(self):
        return QPointF(self.point().x() - self.radius(), 
                       self.point().y() - self.radius())
        
    def point(self):
        return self.cm_to_pixel_point(self.point_model.position)
    
    def setCenterPoint(self, point):
        #point = QPointF(point.x()+ 0.5*self.radius(), point.y()+0.5*self.radius())
        self.point_model.position = self.pixel_point_to_cm(point)        
        #self.setRect(self.drawRect())
                
    def scaleSizeUpdate(self):
        self.setRect(self.drawRect())
                                
    def radius(self):
        return self.style()[RADIUS] * self.scale_size()
        
    def drawRect(self):
        return QRectF(self.topLeft(), QSizeF(2*self.radius(), 2*self.radius()))
     
    def updateStyle(self):
        self.setRect(self.drawRect())
        
            
    def style(self):
        if self._selected:
            return self._select_style
        elif self._highlighted:
            return self._highlight_style
        else:
            return self._style

    def _pen(self):
        if self.__pen is None:
            self.__pen = QPen()        
        
            self.__pen.setColor(QColor(*self.style()[LINE_COLOR]))
            self.__pen.setWidth(self.style()[LINE_WIDTH])
           

        return self.__pen
    
    def _brush(self):
        if self.__brush is None:
            face_color = QColor(*self.style()[FACE_COLOR])
            self.__brush = QBrush(face_color, Qt.SolidPattern)
        return self.__brush
    
    def _markerBrush(self):        
        return QBrush(self.style()[MARKER_COLOR], Qt.SolidPattern)
        
    
    def _markerPen(self):        
        pen = QPen()
        pen.setColor(self.style()[MARKER_COLOR])
        pen.setWidth(0)
        return pen
    
    
    
    
    
class GraphicsSourceNM(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [0, 255, 0],
              LINE_COLOR: [0, 255, 0],
              LINE_WIDTH: 0}
    
    _highlight_style = {RADIUS: 20,
                  FACE_COLOR: [0, 255, 0],
                  LINE_COLOR: [0, 255, 0],
                  LINE_WIDTH: 40}
    
    _select_style = {RADIUS: 20,
                  FACE_COLOR: [0, 255, 0],
                  LINE_COLOR: [0, 255, 0],
                  LINE_WIDTH: 40}
    

class GraphicsSourceCT(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [255, 0, 0],
              LINE_COLOR: [255, 0, 0],
              LINE_WIDTH: 0}
    
    _highlight_style = {RADIUS: 20,
                  FACE_COLOR: [255, 0, 0],
                  LINE_COLOR: [255, 0, 0],
                  LINE_WIDTH: 40}
    _select_style = {RADIUS: 20,
                  FACE_COLOR: [255, 0, 0],
                  LINE_COLOR: [255, 0, 0],
                  LINE_WIDTH: 40}
    

class GraphicsSourceXray(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [0, 0, 255],
              LINE_COLOR: [0, 0, 255],
              LINE_WIDTH: 0}
    
    _highlight_style = {RADIUS: 20,
                  FACE_COLOR: [0, 0, 255],
                  LINE_COLOR: [0, 0, 255],
                  LINE_WIDTH: 0}
    
    _select_style = {RADIUS: 20,
                  FACE_COLOR: [0, 0, 255],
                  LINE_COLOR: [0, 0, 255],
                  LINE_WIDTH: 0}
    

class GraphicsCriticalPoint(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [0, 255, 255],
              LINE_COLOR: [0, 255, 255],
              LINE_WIDTH: 0}
    
    _highlight_style = {RADIUS: 20,
                  FACE_COLOR: [0, 255, 255],
                  LINE_COLOR: [0, 255, 255],
                  LINE_WIDTH: 40}
    
    _select_style = {RADIUS: 20,
                  FACE_COLOR: [0, 255, 255],
                  LINE_COLOR: [0, 255, 255],
                  LINE_WIDTH: 40}
    

class ZoomRect(QGraphicsPolygonItem):
    __pen = None
    def __init__(self, point):
        self.rect = QRectF(point, QSizeF(0,0))
        
        super().__init__(self.poly())
        self.setPen(self._pen())
        
    def poly(self):
        return QPolygonF([self.rect.topLeft(),
                          self.rect.topRight(),
                          self.rect.bottomRight(),
                          self.rect.bottomLeft()])
        
    def _pen(self):
        if self.__pen is None:
    
            self.__pen = QPen()            
            self.__pen.setColor(QColor(0,0,0))
            self.__pen.setWidth(0) # ensures width is always 1 pixel on screen
            
            
        return self.__pen
        
    def set_point(self, point):
        self.rect.setBottomRight(point)
        self.setPolygon(self.poly())
        

        
class GraphicsLine(QGraphicsLineItem, PixelObject):
 
    _style = {MARKER_SIZE: 10,
              FACE_COLOR:  [0, 255, 0],
              LINE_WIDTH: 0,
              LINE_COLOR:  [0, 255, 0]}
    
    _highlight_style = {MARKER_SIZE: 20,
                        LINE_COLOR:  [0, 255, 0],
                        FACE_COLOR: [0, 255, 0],
                        LINE_WIDTH: 0}
    
    
    _select_style = {MARKER_SIZE: 20,
                     LINE_COLOR:  [0, 255, 0],
                     FACE_COLOR: [0, 255, 0],
                     LINE_WIDTH: 0}
    
    _pixel_size_cm = 1
    
    def __init__(self, line_model=None, scale_size=1, pixel_size_cm=1):
        if line_model is None:
            line_model = Wall()
        self.line_model = line_model

        PixelObject.__init__(self, pixel_size_cm=pixel_size_cm, scale_size=scale_size)
        super().__init__(0, 0, 0, 0, pixel_size_cm=pixel_size_cm, scale_size=scale_size)
        
        self.setAcceptHoverEvents(True)
        
        # Create the polygon items for the markers
        self.marker1 = Marker(self)
        self.marker2 = Marker(self)
        
        self.line_model.update_event.connect(self.updateLine)
        self.updateLine()
        self.updateMarkers()
    

    def updateLine(self):    
  
         self.setLine(self._line())
         self.setPen(self._pen())
         self.setLine(self._line())
         self.updateMarkers()
         
    def scaleSizeUpdate(self):        
        self.__pen = None
        self.updateMarkers()
        self.updateLine()
        
    def containsItem(self, item):
         return item in (self.marker1, self.marker2, self)
     
    def updateHighLight(self):
        self.updateLine()
        self.updateMarkers()

    def style(self):
        if self._selected:
            return self._select_style
        elif self._highlighted:
            return self._highlight_style
        else:
            return self._style
    
   
        
    def _pen(self):        
        pen = QPen()
        pen.setWidthF(self.style()[LINE_WIDTH])
        color = self.style()[LINE_COLOR]
        if isinstance(color, list):
            color = QColor(*color)
        else:
            color = QColor(color)
        pen.setColor(color)    
        return pen

    def _markerPen(self):        
        pen = QPen()
        color = self.style()[LINE_COLOR]
        if isinstance(color, list):
            color = QColor(*color)
        else:
            color = QColor(color)
        pen.setColor(color)
        pen.setWidth(0)
        return pen
    
    def _markerBrush(self):    
        color = self.style()[FACE_COLOR]
        if isinstance(color, list):
            color = QColor(*color)
        else:
            color = QColor(color)
            
        return QBrush(color, Qt.SolidPattern)
                        
    def updateMarkers(self):
        # Get the points at the start and end of the line
        p1 = self.line().p1()
       
        p2 = self.line().p2()

        # Calculate the angle and length of the line
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        angle = math.atan2(dy, dx)
        #length = math.sqrt(dx * dx + dy * dy)

       
        

        # Set the transform for the markers to match the line angle and position
        transform1 = QTransform().translate(p1.x(), p1.y()).rotateRadians(angle)
        transform2 = QTransform().translate(p2.x(), p2.y()).rotateRadians(angle + math.pi)

        # Set the polygon items with the points and transform
        
        
        self.marker1.setPolygon(QPolygonF(self.polygonPoints()))
        self.marker1.setTransform(transform1)
        self.marker1.setPen(self._markerPen())
        self.marker1.setBrush(self._markerBrush())

        self.marker2.setPolygon(QPolygonF(self.polygonPoints()))
        self.marker2.setTransform(transform2)
        self.marker2.setPen(self._markerPen())
        self.marker2.setBrush(self._markerBrush())
        
        
class PixelSizeLine(GraphicsLine):
    _style = {MARKER_SIZE: 10,
              FACE_COLOR:  [0, 255, 0],
              LINE_WIDTH: 0,
              LINE_COLOR:  [0, 255, 0]}
    
    _highlight_style = {MARKER_SIZE: 20,
                        LINE_COLOR:  [0, 255, 0],
                        FACE_COLOR: [0, 255, 0],
                        LINE_WIDTH: 0}
    
    _select_style = {MARKER_SIZE: 20,
                        LINE_COLOR:  [0, 255, 0],
                        FACE_COLOR: [0, 255, 0],
                        LINE_WIDTH: 0}
    
    _pixel_size_cm = 1    
    
    def __init__(self, *args, line_model=None, **kwargs):
        if line_model is None:
            line_model = MeasuredGeometry()
        super().__init__(*args, line_model=line_model, **kwargs)
       
    def setLineModel(self, line_model):
        try:
            self.line_model.disconnect()
        except:
            pass
        
        self.line_model = line_model
        self.line_model.update_event.connect(self.updateLine)
                
    
    
    
    def polygonPoints(self):
        # Set the polygon points for the markers
        size = self.style()[MARKER_SIZE] * self.scale_size()
        
        polygon_points = [
            QPointF(-0.5*size, 0.5*size), # top left
            QPointF(0.5*size,  0.5*size), # top right
            QPointF(0.5*size, -0.5*size), # bottom right
            QPointF(-0.5*size, -0.5*size)   # bottomleft
        ]
        return polygon_points
    
    def setP1(self, p1):       
        self.line_model.set_vertex_pixels(0, [p1.x(), p1.y()])
            
    def setP2(self, p2):
        self.line_model.set_vertex_pixels(1, [p2.x(), p2.y()])
        
    def _line(self):
         p1 = QPointF(*self.line_model.vertices_pixels[0])
         p2 = QPointF(*self.line_model.vertices_pixels[1])
         return QLineF(p1, p2)

class WallLine(GraphicsLine):
    _style = {MARKER_SIZE: 10}
    
    _highlight_style = {MARKER_SIZE: 20}
    
    _select_style = {MARKER_SIZE: 20}

    def __init__(self, line_model=None, pixel_size_cm=1, scale_size=1):

        super().__init__(line_model=line_model, scale_size=scale_size,
                         pixel_size_cm=pixel_size_cm)
        
        self.line_model.update_event.connect(self.line_model_updated)
        self.shieldings().styleChanged.connect(self.color_changed)
        self.line_model.parent().shieldingChanged.connect(self.color_changed)
        
    def updateStyle(self):
        
        self.updateLine()
        self.updateMarkers()
        
    def shieldings(self):             
        return self.line_model.parent().parent().shieldings
    
    def shielding(self):       
        for item in self.shieldings().items:                      
            if item.name == self.line_model.shielding:
                return item
        return self.shieldings()[0]
    
    def color_changed(self, shielding):    
        if shielding is self.shielding():
            self.updateStyle()
            
    def line_model_updated(self, event_data):
        src, label, old_value, value = event_data
        if label == labels.VERTICES:
            self.updateStyle()
    
    def style(self):
        style = super().style()            
        style[LINE_WIDTH] = self.shielding().linewidth * self.scale_size()        
        style[LINE_COLOR] = self.shielding().color    
        style[FACE_COLOR] = self.shielding().color
        return style

    def _line(self):
      
        p1 = self.cm_to_pixel_point(self.line_model.vertices[0])
        p2 = self.cm_to_pixel_point(self.line_model.vertices[1])
        return QLineF(p1, p2)
          
    def setP1(self, p1):
        vertex = self.pixel_point_to_cm(p1)
        self.line_model.set_vertex(0, vertex)
            
    def setP2(self, p2):
        vertex = self.pixel_point_to_cm(p2)
        self.line_model.set_vertex(1, vertex)
        
    def polygonPoints(self):
        size = self.style()[MARKER_SIZE] * self.scale_size()
        polygon_points = [
            QPointF(-0.5*size, 0.5*size), # top left
            QPointF(0.5*size,  0.5*size), # top right
            QPointF(0.5*size, -0.5*size), # bottom right
            QPointF(-0.5*size, -0.5*size)   # bottomleft
        ]
        return polygon_points




class MouseInteraction(QWidget):  
    itemSelected = pyqtSignal(object)
    mousePressed = pyqtSignal(QPointF)
    mouseReleased = pyqtSignal(QPointF)
    newPointItem = pyqtSignal(QPointF, str)
    newWallItem = pyqtSignal(QPointF)
    rightClicked = pyqtSignal(QPointF, object, object)
    dragEvent = pyqtSignal(QPointF)
    panEvent = pyqtSignal(QPointF)
    
    _point_setter = None
    _selected_item = None
    def __init__(self, parent=None):
        super().__init__(parent)

        # Connect the mouse press and mouse move events to the relevant methods
        self.parent().mousePressEvent = self.mousePressEvent
        self.parent().mouseMoveEvent = self.mouseMoveEvent
        self.parent().mouseReleaseEvent = self.mouseReleaseEvent

    def mouseOverItem(self, item):
        if not isinstance(item, PixelObject):
            item = None
        if isinstance(item, Marker):
            item = item.parentItem()

        self.highlightItem(item)
            
    def highlightItem(self, highlight_item):  
        for item in self.parent().pixelItems():   
            item.setHighLighted(item is highlight_item)
            
    def selectItem(self, select_item):  
        
        enable_delete = False
        
        for item in self.parent().pixelItems():                          
            item.selectItem(item is select_item)
        
        enable_delete = isinstance(select_item, PixelObject)
        self.parent().toolbar.enable_tool(self.parent().toolbar.DELETE,
                                          enable_delete)
            
        
        self.itemSelected.emit(select_item) 
            
    def selectedItem(self):
        for item in self.parent().pixelItems():  
            if item.selected():
              
                return item
            

    def startMoveItem(self, item, marker=None):
        if isinstance(item, (WallLine, PixelSizeLine)):    
            if item.marker1 == marker:               
                self._point_setter = item.setP1
            elif item.marker2 == marker:
                self._point_setter = item.setP2
           
        elif isinstance(item, GraphicsPoint):
            self._point_setter = item.setCenterPoint
            
    def startZoom(self, point):
        self._zoomrect = ZoomRect(point)
        self._point_setter = self._zoomrect.set_point
        self.parent().scene().addItem(self._zoomrect)
    
    
    def itemAt(self, pos):
        item = self.parent().itemAt(pos)

        if isinstance(item, Marker):
            marker = item
            item = marker.parentItem()
        else:
            marker = None
            
        return item, marker
    
    def mousePressEvent(self, event: QMouseEvent):
        # Get the position of the mouse click
        
        item, marker = self.itemAt(event.pos())

        # Convert the position to scene coordinates
        self.mouse_press_point = self.parent().mapToScene(event.pos())
       
        #self.mouseDownEvent.emit(self.mouse_press_point)
        
        tool = self.parent().toolbar.selected_tool()
        
        
        if event.button() == Qt.RightButton:
            self.rightClicked.emit(self.mouse_press_point, item, marker)
        elif event.button() != Qt.LeftButton:
            return        
        elif tool == Toolbar.WALL:
            self.newWallItem.emit(self.mouse_press_point)
        elif tool is None and item is not None and item is self.selectedItem():
            self.startMoveItem(item, marker=marker)
        elif tool is None and item is not None:
            self.selectItem(item)
        elif tool == Toolbar.ZOOM:
            self.startZoom(self.mouse_press_point)
        elif tool in (Toolbar.SOURCE_NM, Toolbar.SOURCE_CT, Toolbar.SOURCE_XRAY,
                      Toolbar.CRITICAL_POINT):
            self.newPointItem.emit(self.mouse_press_point, tool)
        elif tool == Toolbar.MOVE:
            self.startDrag()
            self._point_setter = self.drag
        elif tool == Toolbar.PAN:
            self.startDrag()
            self._point_setter = self.pan
        self.mousePressed.emit(self.mouse_press_point)
        
    def startDrag(self):
        self.parent().setCursor(Qt.ClosedHandCursor)
        self._current_position = self.mouse_press_point
        
        
    def drag(self, position):
       
        delta = QPointF(position.x() - self._current_position.x(),
                        position.y() - self._current_position.y())
        
        self.dragEvent.emit(delta)
        self._current_position = position
    
    
    def pan(self, position):
       
        delta = QPointF(position.x() - self._current_position.x(),
                        position.y() - self._current_position.y())
        
        self.panEvent.emit(delta)
        self._current_position = position
        
            
    def finishZoom(self):
        if self._zoomrect is not None:            
            self.parent().scene().removeItem(self._zoomrect)                
            self.parent().setZoomRect(self._zoomrect.rect)
            
        
    def mouseReleaseEvent(self, event: QMouseEvent):
        self.parent().setCursor(Qt.ArrowCursor)
        # Get the position of the mouse
        mouse_pos = event.pos()
      
        # Convert the position to scene coordinates
        scene_pos = self.parent().mapToScene(mouse_pos)
        
        #self.mouseReleaseEvent.emit(scene_pos)
        
        tool = self.parent().toolbar.selected_tool()
     
        if self._point_setter:
            
            self.mouseMoveEvent(event)
   
            self._point_setter = None
            
            if tool == Toolbar.ZOOM:
                self.finishZoom()
                
        self.mouseReleased.emit(scene_pos)
        

    def mouseMoveEvent(self, event: QMouseEvent):
     
        # Get the position of the mouse
        mouse_pos = event.pos()
      
        # Convert the position to scene coordinates
        scene_pos = self.parent().mapToScene(mouse_pos)
    
        #self.mouseMoveEvent.emit(scene_pos)
        
        if self._point_setter:
            self._point_setter(scene_pos)
            self.parent().scene().update()
            
        else:
            tool = self.parent().toolbar.selected_tool()
            
            if tool is None:
                # Find the item that the mouse is currently hovering over
                item, marker = self.itemAt(mouse_pos)
                
                self.mouseOverItem(item)
                
     

class FloorplanController():
    _pixel_size_line = None
    _item_selected = None
    model = None
    def __init__(self, model=None, view=None, parent=None):
        self.parent = parent
        
        if view is None:
            view = FloorplanView()
        
        self.view = view
        self.mouse = MouseInteraction(self.view)
        self.set_model(model)
    
        self.set_callbacks()
        
    def set_callbacks(self):        
        self.view.toolbar.buttonClick.connect(self.toolbar_cbk)
        self.mouse.newPointItem.connect(self.new_point_model)
        self.mouse.newWallItem.connect(self.start_draw_wall)
        self.mouse.dragEvent.connect(self.move_model)
        self.mouse.panEvent.connect(self.pan_view)
        
    def select_item(self, item):
        if isinstance(item, ModelItem):
            item = self.pixel_item_for_model_item(item)
        
        if isinstance(item, PixelObject):
            self.mouse.selectItem(item)
        
        
        
    def toolbar_cbk(self, item):             
         if item == Toolbar.PYSHIELD:
             self.show_dosemap()
             
         elif item == Toolbar.RESET:
             self.view.resetZoom()
         elif item == Toolbar.FLOORPLAN:
              self.refresh()
         elif item == Toolbar.DELETE:
             self.delete()
    
    def move_model(self, delta):
        delta_cm = [self.pixelSizeCM() * delta.x(),
                    self.pixelSizeCM() * delta.y()]
        self.model.shift_cm(*delta_cm)
        
    def pan_view(self, delta):
        hvalue = self.view.horizontalScrollBar().value()
        vvalue = self.view.verticalScrollBar().value()
        
        hvalue -= delta.x()
        vvalue -= delta.y()
        
        self.view.horizontalScrollBar().setValue(int(round(hvalue)))
        self.view.verticalScrollBar().setValue(int(round(vvalue)))
    
    def set_floorplan(self):
        
        floorplan = self.model.floorplan.image
        
        qimage = qimage2ndarray.array2qimage(floorplan)
        
        self.view.addFloorplan(QPixmap.fromImage(qimage))
        
    def selectedItem(self):
        for pixel_item in self.view.pixelItems():
            if pixel_item.selected():
                return pixel_item
    
        
    
    def delete(self):
       
        
        pixel_item = self.selectedItem()
        
        if pixel_item is None:
            return
        
        if isinstance(pixel_item, GraphicsPoint):
            model_item = pixel_item.point_model
        elif isinstance(pixel_item, WallLine):
            model_item = pixel_item.line_model
        
        sequence = self.model.sequence_for_item(model_item)
       
        sequence.deleteItem(model_item)
        
        
      
    
    def refresh(self):
        self.view.clear()
        
        self.set_floorplan()
        
        self.add_pixel_items()
        
    def disconnect_model(self):       
        self._pixel_size_line = None
    
    def set_model(self, model):
                    
        self.model = model
        self.view.clear()
        self.set_floorplan()
        
        
        
        
        for sequence in (self.model.sources_nm,
                         self.model.sources_ct,
                         self.model.sources_xray,
                         self.model.critical_points,
                         self.model.walls):
            
            cbk = partial(self.model_item_about_to_be_removed, sequence)
            sequence.rowsAboutToBeRemoved.connect(cbk)
            
            cbk = partial(self.model_item_removed, sequence)
            sequence.rowsRemoved.connect(cbk)
            
            cbk = partial(self.model_item_inserted, sequence)
            sequence.rowsInserted.connect(cbk)
            
        self.add_pixel_items()
        
        # select first non pixelsizeline item
        if len(self.view.pixelItems()) > 0:
            item = self.view.pixelItems()[0]
            if not isinstance(item, PixelSizeLine):
                self.select_item(item)
            else:
                if len(self.view.pixelItems()) > 1:
                    self.select_item(self.view.pixelItems()[1])
        
        
            
    def model_item_inserted(self, sequence, index):
        # new item is always last in sequnce. PyQt5 listmodel doesn't return
        # a valid index. 
        model_item = sequence.itemAtIndex(index)
        self.add_pixel_item(model_item)
        self.select_item(model_item)
        

    def new_point_model(self, pos, item_label, interactive=True):
        pixel_size_cm=self.model.floorplan.geometry.pixel_size_cm
        pixel_sizer = PixelObject(pixel_size_cm=pixel_size_cm)
        
        pos_cm = pixel_sizer.pixel_point_to_cm(pos)
        
        if item_label in (Toolbar.SOURCE_NM, labels.SOURCES_NM):
            try:
                current_item = self.parent.controllers[labels.SOURCES_NM].item_in_view()
            except:
                current_item = SourceNM()
            
            model_items = self.model.sources_nm
        
        elif item_label in (Toolbar.SOURCE_CT, labels.SOURCES_CT):
            try:
                current_item = self.parent.controllers[labels.SOURCES_CT].item_in_view()
            except:
                current_item = SourceCT()
            
            model_items = self.model.sources_ct
        
        elif item_label in (Toolbar.SOURCE_XRAY, labels.SOURCES_XRAY):
            try:
                current_item = self.parent.controllers[labels.SOURCES_XRAY].item_in_view()
            except:
                current_item = SourceXray()
            
            model_items = self.model.sources_xray
        
        elif item_label in (Toolbar.CRITICAL_POINT, labels.CRITICAL_POINTS):
            try:
                current_item = self.parent.controllers[labels.CRITICAL_POINTS].item_in_view()
            except:
                current_item = CriticalPoint()
            
            model_items = self.model.critical_points
        else:
            raise ValueError(item_label)
        if current_item is None:
            new_item = model_items.item_class()
        else:
            new_item = model_items.item_class.from_dict(current_item.to_dict())            
        new_item.position = pos_cm                        
        new_item.name = new_item.default_name
        model_items.addItem(new_item)
        graphics_item = self.pixel_item_for_model_item(new_item)
        graphics_item.selectItem(True)
        if interactive:
            self.mouse._point_setter = graphics_item.setCenterPoint
        
    
    def model_item_about_to_be_removed(self, sequence, index):
        # remove graphics item
        model_item = sequence.itemAtIndex(index)
        
        pixel_item = self.pixel_item_for_model_item(model_item)
       
        if pixel_item is not None:            
            self.view.scene().removeItem(pixel_item)        
            del pixel_item
            
    def model_item_removed(self, sequence, index):
        if len(sequence) > 0:                        
            row = index.row()
            if row >= len(sequence):
                row -= 1
            model_item = sequence.itemAtIndex(row)
            self.select_item(model_item)

    def start_draw_wall(self, pos):
        pixel_sizer = self.model.floorplan.geometry.pixels_to_cm              
        pos_cm = pixel_sizer([pos.x(), pos.y()])
        
        try:
            shielding = self.parent.controllers[labels.SHIELDING].item_in_view().name
        except:
            shielding = labels.EMPTY_SHIELDING
        
        model_item = Wall(vertices=[pos_cm, pos_cm], shielding=shielding)           
        self.model.walls.addItem(model_item)
        
        pixel_item = self.pixel_item_for_model_item(model_item)
        pixel_item.selectItem(True)
        self.mouse._point_setter = pixel_item.setP2
        
    def floorplan_update(self, event_data):
        if event_data[1] == labels.GEOMETRY:
            for item in self.view.pixelItems():
                if item is not self.pixelSizeLine():
                    item.setPixelSizeCM(self.model.floorplan.geometry.pixel_size_cm)
        elif event_data[1] == labels.IMAGE:
            self.set_floorplan()
            
    def removePixelSizeLine(self):
        if self._pixel_size_line is not None:
            self.view.scene().removeItem(self._pixel_size_line) 
                                        
    def pixelSizeLine(self):
        if self._pixel_size_line is None:                      
            self._pixel_size_line = PixelSizeLine()
            self.view.scene().addItem(self._pixel_size_line)    
        return self._pixel_size_line

    def pixelSizeCM(self):
        return self.model.floorplan.geometry.pixel_size_cm
    
    def pixel_item_for_model_item(self, model_item):
        if isinstance(model_item, PixelObject):
            return model_item
        
        for pixel_item in self.view.pixelItems():                
            if isinstance(pixel_item, WallLine):
                if pixel_item.line_model is model_item:
                    return pixel_item
            elif isinstance(pixel_item, GraphicsPoint):             
                if pixel_item.point_model is model_item:
                    return pixel_item


    def add_pixel_items(self):
        for model_item in [*self.model.sources_nm,
                           *self.model.sources_ct,
                           *self.model.sources_xray,
                           *self.model.walls,
                           *self.model.critical_points]:
            self.add_pixel_item(model_item)
        
        
    def add_pixel_item(self, model_item):
        if isinstance(model_item, SourceNM):
            pixel_item = GraphicsSourceNM(model_item, 
                                       pixel_size_cm=self.pixelSizeCM(),
                                       scale_size=self.view.viewScale())
            
        elif isinstance(model_item, SourceXray):
            pixel_item = GraphicsSourceXray(model_item, 
                                         pixel_size_cm=self.pixelSizeCM(),
                                         scale_size=self.view.viewScale())
            
        elif isinstance(model_item, SourceCT):
            pixel_item = GraphicsSourceCT(model_item, 
                                         pixel_size_cm=self.pixelSizeCM(),
                                         scale_size=self.view.viewScale())
            
        elif isinstance(model_item, CriticalPoint):
           
            pixel_item = GraphicsCriticalPoint(model_item, 
                                            pixel_size_cm=self.pixelSizeCM(),
                                            scale_size=self.view.viewScale())
        elif isinstance(model_item, Wall):
            pixel_item = WallLine(line_model=model_item, 
                                  pixel_size_cm=self.pixelSizeCM(),
                                  scale_size=self.view.viewScale())
        else:
            raise TypeError(type(model_item))
        
        self.last_item_added = pixel_item
        
        self.view.addItem(pixel_item)
        
    def show_dosemap(self):
        model = self.model.to_dict()
        model[labels.DOSEMAP][labels.ENGINE] = labels.PYSHIELD
        model[labels.SOURCES_XRAY] = []
        model[labels.SOURCES_CT] = []
        
        dosemap = Dosemapper(multi_cpu=False).get_dosemap(model)
        if dosemap is not None:        
            dosemap = np.flipud(dosemap)    
            self.set_dosemap(dosemap)
            self.plot_contours()
        else:
            print('No dosemap could be calculated. Possibly no sources defined or all sources are disabled!')
        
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
        self.view.addDosemap(QPixmap.fromImage(qdosemap))
                
    def plot_contours(self):
        self.view.removeContours()
        
        dosemap = self.resized_dosemap
        
        
        styles = self.model.dosemap_style.contour_lines
        
        
        for style in styles:
            level, line_color, line_style, line_width, _ = style
            contour = GraphicsContourItem(dosemap,
                                          level=level,
                                          line_style=line_style,
                                          line_color=line_color,
                                          line_width=line_width)
            
            self.view.scene().addItem(contour)
        
      

class GraphicsContourItem(QGraphicsPathItem):
    def __init__(self, dosemap, level=1, line_style='solid', line_color='red',
                 line_width=0):
        self.dosemap = dosemap
        self.level = level
        self.line_style = line_style
        self.line_width = line_width
        self.line_color = line_color
        super().__init__(self.path())
      
        self.setPen(self._pen())

    def _pen(self):
        line_style = self.line_style
        if line_style == 'dashed':
            line_style = Qt.DashLine
        elif line_style == 'solid':
            line_style = Qt.SolidLine
        elif line_style == 'dashdot':
            line_style = Qt.DashDotLine
        elif line_style == 'dotted':
            line_style = Qt.DotLine
            
        pen = QPen(QColor(self.line_color), self.line_width, line_style)
        return pen
    
    def path(self):
        path = QPainterPath()
        for polygon in self.polygons():            
            path.addPolygon(polygon)           
        return path
        
    def np_contours(self):
        return find_contours(self.dosemap, self.level)
    
    def polygons(self):
        polygons = []
        for np_contour in self.np_contours():
            points = [QPointF(pi[1], pi[0]) for pi in np_contour]
            polygon = QPolygonF(points)
            polygons += [polygon]
        return polygons
    
   
        
        

class FloorplanView(QGraphicsView):
    _zoomRect = None
    _floorplan = None
    _dosemap = None
    
    def __init__(self, scene=None, toolbar=None, parent=None):        
        if scene is None:
            scene = QGraphicsScene()
        
        super().__init__(scene, parent=parent)        
        if toolbar is None:
            toolbar = Toolbar()
        self.toolbar = toolbar
        self.setRenderHint(QPainter.HighQualityAntialiasing)
        
    
    def addFloorplan(self, pixmap):
        self.removeFloorplan()                        
        self._floorplan = QGraphicsPixmapItem(pixmap)
        self._floorplan.setZValue(-2)          
        self.scene().addItem(self._floorplan)
       
        size = self._floorplan.pixmap().size()
        scene_rect = QRectF(0, 0, size.width(), size.height())
        self.scene().setSceneRect(scene_rect)           
        
        self.resetZoom()
    # def setSceneRect(self):
    #     pass
                
    def addDosemap(self, pixmap):     
        self.removeDosemap()
        self._dosemap = QGraphicsPixmapItem(pixmap)
        self._dosemap.setZValue(-1)          
        self.scene().addItem(self._dosemap)
        
    def removeContours(self):
        for item in self.scene().items():
            if isinstance(item, GraphicsContourItem):
                self.scene().removeItem(item)
        
    def removeFloorplan(self):
        if self._floorplan is not None:
            if self._floorplan in self.scene().items():
                self.scene().removeItem(self._floorplan)
    def removeDosemap(self):
        if self._dosemap is not None:
            if self._dosemap in self.scene().items():
                self.scene().removeItem(self._dosemap)
        
    def zoomRect(self):
        if self._zoomRect is None:            
            self._zoomRect = self.scene().sceneRect()                
        return self._zoomRect
    
    def setZoomRect(self, rect):
        
        self._zoomRect = rect
        self.fit_view()
        
    def resetZoom(self):
        self._zoomRect = None
        self.fit_view()
        
    def viewScale(self):
        pixel_height = self.parent().size().height()
        graphics_height = self.zoomRect().height()
        if graphics_height == 0:
            graphics_height = pixel_height
        
        return graphics_height / pixel_height

    def pixelItems(self):
        return [item for item in self.scene().items() if isinstance(item, PixelObject)]
    
    def setVisiblePixelItems(self, visible):
        for item in self.pixelItems():
            item.setVisible(visible)
    
    def scaleItems(self):    
        for item in self.scene().items():           
            if isinstance(item, PixelObject):        
                item.setScaleSize(self.viewScale())
        
    def resizeEvent(self, *args):
  
        self.fit_view()
        
        super().resizeEvent(*args)
        
    def addItem(self, item):        
        self.items().append(item)
        self.scene().addItem(item)
                    

    def fit_view(self):        
        self.scaleItems()
        self.fitInView(self.zoomRect(), Qt.KeepAspectRatio)
          
    def clear(self):        
        self.scene().clear()
        self._zoomRect = None
        self._floorplan = None
        self._items = None
        self.resetZoom()
        
        

if __name__ == '__main__':
    
    app = QApplication([])
    
    
    project = '../../example_projects/SmallProject/project.zip'

    model = Model.load_from_project_file(project)
    window = QMainWindow()
    
    view = FloorplanView(parent=window)
    contr = FloorplanController(model=model, view=view)
    window.addToolBar(view.toolbar)
    #widget = contr.view
    window.setCentralWidget(view)
    
    
   
    
    
    

    
    window.show()
    app.exec_()
