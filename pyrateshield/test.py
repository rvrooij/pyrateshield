from PyQt5.QtWidgets import QGraphicsEllipseItem, QGraphicsPixmapItem, QToolBar, QPushButton, QWidget, QHBoxLayout, QApplication, QGraphicsPolygonItem, QMainWindow, QGraphicsScene, QGraphicsView, QGraphicsLineItem
from PyQt5.QtGui import QPen, QIcon,  QPainter, QMouseEvent, QTransform, QPolygonF, QBrush, QColor, QPixmap, QImage
from PyQt5.QtCore import Qt, QPointF, QPoint, QSize, pyqtSignal, QRectF, QSizeF, QLineF
import imageio
import numpy as np
import math
from pyrateshield.model import Model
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
from pyrateshield import Observable
from pyrateshield.toolbar import Toolbar   
from pyrateshield.model_items import Wall, SourceNM, SourceCT, SourceXray, CriticalPoint


LINE_WIDTH = 'line_width'
LINE_COLOR = 'line_color'
FACE_COLOR = 'face_color'
RADIUS = 'radius'
MARKER_FACE_COLOR = 'marker_face_color'
MARKER_LINE_COLOR = 'marker_line_color'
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
    
    def __init__(self, pixel_size_cm=1):

        self._pixel_size_cm = pixel_size_cm
        
        
    def pixelSizeCM(self):
        return self._pixel_size_cm
    
    def setPixelSizeCM(self, pixel_size_cm):
        self._pixel_size_cm = pixel_size_cm
        
    def cm_to_pixel_point(self, value):
        return QPointF(*[vi/self.pixelSizeCM() for vi in value])
    
    def pixel_point_to_cm(self, point):
        return [point.x()*self.pixelSizeCM(), point.y()*self.pixelSizeCM()]
    
    

class GraphicsPoint(QGraphicsEllipseItem, PixelObject):
    _scale = 1
    __pen = None
    __brush = None
    _point = None
    _style = {RADIUS: 10,
              FACE_COLOR: [0, 255, 0],
              LINE_COLOR: [0, 255, 0],
              LINE_WIDTH: 0}
    
    _highlight = {RADIUS: 50,
                  FACE_COLOR: [0, 255, 0],
                  LINE_COLOR: [0, 255, 0],
                  LINE_WIDTH: 0}
    
    _highlighted = False
    
    def __init__(self, source=None, pixel_size_cm=1, scale=1):  
        
        self.source = source        
        self._scale = scale
        PixelObject.__init__(self, pixel_size_cm=pixel_size_cm)
        # Weird behaviour, QGraphicsEllipseItem calls also constructor 
        # PixelObject and passes pixel_size_cm on
        QGraphicsEllipseItem.__init__(self, self.drawRect(), 
                                      pixel_size_cm=pixel_size_cm)
        
       
        self.setPen(self._pen())
        self.setBrush(self._brush())    
        self.setAcceptHoverEvents(True)
        self.source.update_event.connect(self.source_updated)
        
    def source_updated(self, event_data):
        src, label, old_value, value = event_data
        if src is not self.source:
            # should not happen debug purpuses
            raise RuntimeError()
        if label == labels.POSITION:
            self.setRect(self.drawRect())
        
    
    def point(self):
        return self.cm_to_pixel_point(self.source.position)
    
    def setPoint(self, point):
        self.source.position = self.pixel_point_to_cm(point)        
        #self.setRect(self.drawRect())
        
        
    def setScale(self, scale):
        self._scale = scale
        self.setRect(self.drawRect())
        
    def scale(self):
        return self._scale
                    
    # def setCanvasSize(self, canvas_size):
    #     self._canvas_size = canvas_size
    #     self.setRect(self.drawRect())
        
    # def canvasSize(self):
    #     return self._canvas_size
        
    def drawRect(self):
        radius = self.style()[RADIUS] * self.scale()
  
        topleft = QPointF(self.point().x() - radius, self.point().y()-radius)
        return QRectF(topleft, QSizeF(2*radius, 2*radius))
     
    def move(self, new_position):
        radius = self.style()[RADIUS]
        point = self.point()
        
        point.setX(new_position.x() - radius)
        point.setY(new_position.y() - radius)        
        self.setPoint(point)
        
        
    def highlighted(self):
        return self._highlighted
        
    def setHighLighted(self, highlighted):  
        if highlighted is not self.highlighted():
            if highlighted:
                self.setZValue(10)
            else:
                self.setZValue(0)
                
            self._highlighted = highlighted
            
            self.setRect(self.drawRect())

    def style(self):
        if self._highlighted:
            return self._highlight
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
    
    
    
    
class GraphicsSourceNM(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [0, 255, 0],
              LINE_COLOR: [0, 255, 0],
              LINE_WIDTH: 0}
    
    _highlight = {RADIUS: 20,
                  FACE_COLOR: [0, 255, 0],
                  LINE_COLOR: [0, 255, 0],
                  LINE_WIDTH: 40}

class GraphicsSourceCT(GraphicsPoint):
    _style = {RADIUS: 0.02,
              FACE_COLOR: [255, 0, 0],
              LINE_COLOR: [255, 0, 0],
              LINE_WIDTH: 0}
    
    _highlight = {RADIUS: 10,
                  FACE_COLOR: [255, 0, 0],
                  LINE_COLOR: [255, 0, 0],
                  LINE_WIDTH: 40}

class GraphicsSourceXray(GraphicsPoint):
    _style = {RADIUS: 0.01,
              FACE_COLOR: [0, 0, 255],
              LINE_COLOR: [0, 0, 255],
              LINE_WIDTH: 0}
    
    _highlight = {RADIUS: 0.02,
                  FACE_COLOR: [0, 0, 255],
                  LINE_COLOR: [0, 0, 255],
                  LINE_WIDTH: 40}

class GraphicsCriticalPoint(GraphicsPoint):
    pass
    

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
        

        
    
class WallLine(QGraphicsLineItem, PixelObject):
    _pixel_size_cm = 1
    
    _style = {MARKER_SIZE: 10}
    
    _highlight_style = {MARKER_SIZE: 20}
    
    __pen = None
    
    _highlight = False
    
    def __init__(self, wall=None, pixel_size_cm=None, scale=1, 
                 shieldings=None):
        if shieldings is None:
            raise
       
        self.shieldings = shieldings        
        self._scale = scale
        if wall is None:
            wall = Wall()
        self.wall = wall
        self._pixel_size_cm = pixel_size_cm
        
        
        p1 = self.cm_to_pixel_point(self.wall.vertices[0])
        p2 = self.cm_to_pixel_point(self.wall.vertices[1])
        
        
        PixelObject.__init__(self, pixel_size_cm=pixel_size_cm)
        super().__init__(p1.x(), p1.y(), p2.x(), p2.y(),
                         pixel_size_cm=pixel_size_cm)
        
     
        
        # self.setPen(self.pen)
        self.setAcceptHoverEvents(True)

        # Create the polygon items for the markers
        self.marker1 = Marker(self)
        self.marker2 = Marker(self)

        # Update the line and markers to their initial positions
        #self.updateLine()
        self.updateMarkers()
        self.updateLine()
        
        self.wall.update_event.connect(self.wall_updated)
    
    def shielding(self):
        for item in self.shieldings:
            if item.name == self.wall.shielding:
                return item
            return self.shieldings[0]
            
    def setScale(self, scale):
    
        self._scale = scale
        self.updateMarkers()
        self.updateLine()
        
    def scale(self):
        return self._scale
    
    def setVerticesByLine(self, line):
        self.wall.set_vertex(0, self.pixel_point_to_cm(line.p1()))
        self.wall.set_vertex(1, self.pixel_point_to_cm(line.p2()))
       
    
    def wall_updated(self, event_data):
        src, label, old_value, value = event_data
        if label == labels.VERTICES:
            self.updateLine()
            self.updateMarkers()
    
    def _pen(self):
        if self.__pen is None:
            pen = QPen()
            pen.setWidth(int(self.style()[LINE_WIDTH]))
            pen.setColor(self.style()[LINE_COLOR])
            self.__pen = pen
            
        return self.__pen
        

        
    def style(self):
        if self.highlight():
            style = self._highlight_style
        else:
            style = self._style
            
        style[LINE_WIDTH] = self.shielding().linewidth
        style[LINE_COLOR] = QColor(self.shielding().color)
        style[MARKER_FACE_COLOR] = QColor(self.shielding().color)
        return style
    
    def _markerBrush(self):        
        return QBrush(self.style()[MARKER_FACE_COLOR], Qt.SolidPattern)
        
    
    def _markerPen(self):        
        pen = QPen()
        pen.setColor(self.style()[MARKER_FACE_COLOR])
        return pen
        
    def setHighLighted(self, highlight):
        if self._highlight != highlight:
            if highlight:
                self.setZValue(10)
            else:
                self.setZValue(0)
            self._highlight = highlight
            self.updateLine()
            self.updateMarkers()
        
    def highlight(self):
        return self._highlight
    
    def containsItem(self, item):
        return item in (self.marker1, self.marker2, self)
    
    def _line(self):
        p1 = self.cm_to_pixel_point(self.wall.vertices[0])
        p2 = self.cm_to_pixel_point(self.wall.vertices[1])
        return QLineF(p1, p2)
        
    def updateLine(self):    
        self.setPen(self._pen())
        self.setLine(self._line())
                
    def setP1(self, p1):
        vertex = self.pixel_point_to_cm(p1)
        self.wall.set_vertex(0, vertex)
            
    def setP2(self, p2):
        vertex = self.pixel_point_to_cm(p2)
        self.wall.set_vertex(1, vertex)
                
    def updateMarkers(self):
        # Get the points at the start and end of the line
        p1 = self.line().p1()
       
        p2 = self.line().p2()

        # Calculate the angle and length of the line
        dx = p2.x() - p1.x()
        dy = p2.y() - p1.y()
        angle = math.atan2(dy, dx)
        #length = math.sqrt(dx * dx + dy * dy)

        # Set the polygon points for the markers
        size = self.style()[MARKER_SIZE] * self.scale()
        polygon_points = [
            QPointF(-0.5*size, 0.5*size), # top left
            QPointF(0.5*size,  0.5*size), # top right
            QPointF(0.5*size, -0.5*size), # bottom right
            QPointF(-0.5*size, -0.5*size)   # bottomleft
        ]

        # Set the transform for the markers to match the line angle and position
        transform1 = QTransform().translate(p1.x(), p1.y()).rotateRadians(angle)
        transform2 = QTransform().translate(p2.x(), p2.y()).rotateRadians(angle + math.pi)

        # Set the polygon items with the points and transform
        
        
        self.marker1.setPolygon(QPolygonF(polygon_points))
        self.marker1.setTransform(transform1)
        self.marker1.setPen(self._markerPen())
        self.marker1.setBrush(self._markerBrush())

        self.marker2.setPolygon(QPolygonF(polygon_points))
        self.marker2.setTransform(transform2)
        self.marker2.setPen(self._markerPen())
        self.marker2.setBrush(self._markerBrush())



class MouseInteraction(QWidget):    
    new_item = pyqtSignal(object)
    item_selected = pyqtSignal(object)
    _point_setter = None
    last_highliged_item = None
    _selected_item = None
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        
        
        # Connect the mouse press and mouse move events to the relevant methods
        self.parent.view.mousePressEvent = self.mousePressEvent
        self.parent.view.mouseMoveEvent = self.mouseMoveEvent
        self.parent.view.mouseReleaseEvent = self.mouseReleaseEvent

    def pan(self, mouse_position):
     
        if self._zoomrect is None or not isinstance(self._zoomrect, QRectF):
            return
        
        delta = mouse_position - self.mouse_press_point
       
        
        zoomrect = copy.copy(self._zoomrect)
        zoomrect.translate(QPointF(-1*delta.x(), -1*delta.y()))
        self.parent.view.setZoomRect(zoomrect)
        
    def setSelectedItem(self, item):
        if not isinstance(item, PixelObject):
            item = None
        if isinstance(item, Marker):
            item = item.parentItem()
            
        if item is not self._selected_item:
            if self._selected_item is not None:
                self._selected_item.setHighLighted(False)
            
            self.highlightItem(item)
            
            self._selected_item = item
            self.item_selected.emit(item)
            
    def selectedItem(self):
        return self._selected_item
        
    
    def getLineForMarker(self, marker):
        for line in self.parent.wall_lines:
            if line.containsItem(marker):
                return line
    
    def mouseOverItem(self, item):
        if not isinstance(item, PixelObject):
            item = None
        if isinstance(item, Marker):
            item = item.parentItem()
    
        if self.selectedItem() is None:
           
            self.highlightItem(item)
            
    def highlightItem(self, item):   
        if self.last_highliged_item is not None:
            if item is None or self.last_highliged_item is not item:
                self.last_highliged_item.setHighLighted(False)
        if item is not None:        
            item.setHighLighted(True)
        
        self.last_highliged_item = item
        
    def startMoveItem(self, item, marker=None):
        if isinstance(item, WallLine):    
            if item.marker1 == marker:
               
                self._point_setter = item.setP1
            elif item.marker2 == marker:
                self._point_setter = item.setP2
           
        elif isinstance(item, GraphicsPoint):
            self._point_setter = item.move
            
    def startZoom(self, point):
        self._zoomrect = ZoomRect(point)
        self._point_setter = self._zoomrect.set_point
        self.parent.view.scene().addItem(self._zoomrect)


    def startNewWall(self, point):        
        new_wall = Wall()        
        self.parent.model.walls.append(new_wall)
        
        line = QLineF(point, point)
        new_wall_line = WallLine(wall=new_wall, 
                                 pixel_size_cm=self.pixelSizeCM(),
                                 scale=self.parent.view.viewScale(),
                                 shieldings=self.parent.model.shieldings)
      
        new_wall_line.setVerticesByLine(line)
       
        self.parent.wall_lines.append(new_wall_line)
        self.setSelectedItem(new_wall_line)
        self.parent.view.scene().addItem(new_wall_line)
        self._point_setter = new_wall_line.setP2
        
    def startNewSource(self, point, tool):
        if tool == Toolbar.SOURCE_NM:
            source = SourceNM()
            point_class = GraphicsSourceNM
            
        elif tool == Toolbar.SOURCE_CT:
            source = SourceCT()
            point_class = GraphicsSourceCT
            
        elif tool == Toolbar.SOURCE_XRAY:
            source = SourceXray()                
            point_class = GraphicsSourceXray
            
        elif tool == Toolbar.CRITICAL_POINT:
            source = CriticalPoint()
            point_class = GraphicsCriticalPoint
            
        
        item = point_class(source=source, 
                           pixel_size_cm=self.pixelSizeCM(),
                           scale=self.parent.view.viewScale())
        
        item.setPoint(point)
        
        self.parent.view.scene().addItem(item)
        self.setSelectedItem(item)
        self._point_setter = item.setPoint
        
        
    
    def pixelSizeCM(self):
        return self.parent.model.floorplan.geometry.pixel_size_cm
    
    def itemAt(self, pos):
        item = self.parent.view.itemAt(pos)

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
        self.mouse_press_point = self.parent.view.mapToScene(event.pos())
       
        
        tool = self.parent.view.toolbar.selected_tool()
        
        if tool == Toolbar.WALL:
            self.startNewWall(self.mouse_press_point)
        elif tool is None and self.selectedItem() is item:
            self.startMoveItem(item, marker=marker)
        elif tool is None and self.selectedItem() is not item:
            self.setSelectedItem(item)
        elif tool == Toolbar.ZOOM:
            self.startZoom(self.mouse_press_point)
        elif tool in (Toolbar.SOURCE_NM, Toolbar.SOURCE_CT, Toolbar.SOURCE_XRAY,
                      Toolbar.CRITICAL_POINT):
            self.startNewSource(self.mouse_press_point, tool)
            
    def finishZoom(self):
        if self._zoomrect is not None:            
            self.parent.view.scene().removeItem(self._zoomrect)                
            self.parent.view.setZoomRect(self._zoomrect.rect)
            
        
    def mouseReleaseEvent(self, event: QMouseEvent):
        
        tool = self.parent.view.toolbar.selected_tool()
     
        if self._point_setter:
            self.mouseMoveEvent(event)

            self._point_setter = None
            
            if tool == Toolbar.ZOOM:
                self.finishZoom()

    def mouseMoveEvent(self, event: QMouseEvent):
     
        # Get the position of the mouse
        mouse_pos = event.pos()
      
        # Convert the position to scene coordinates
        scene_pos = self.parent.view.mapToScene(mouse_pos)
    
        
        if self._point_setter:
            self._point_setter(scene_pos)
            self.parent.view.scene().update()
            
        else:
            tool = self.parent.view.toolbar.selected_tool()
            
            if tool is None and self.selectedItem() is None:
                # Find the item that the mouse is currently hovering over
                item, marker = self.itemAt(mouse_pos)
                
                self.mouseOverItem(item)
                
     

class FloorplanController():
    _wall_lines = None
    _sources = None
    def __init__(self, model=None, view=None, legacy=True):
        self.model = model
        
        
                
        
        
        if view is None:
            view = FloorplanView()

        self.view = view
        self.set_callbacks()
        self.set_floorplan()
        
        if legacy:
            self.set_legacy()
        self.mouse = MouseInteraction(self)
        self.add_walls()
        self.add_sources()
        
        
    def set_legacy(self):
        
        psize = self.model.floorplan.geometry.pixel_size_cm
        height = self.view.canvas().size().height() * psize 
        for wall in self.model.walls:
            
            wall.vertices[0][1] = height - wall.vertices[0][1]
            wall.vertices[1][1] = height - wall.vertices[1][1]
        
        
        for source in [*self.model.sources_ct,
                       *self.model.sources_xray,
                       *self.model.sources_nm]:
           
            source.position[1] = height - source.position[1]
     
    
    @property
    def wall_lines(self):
        if self._wall_lines is None:
            self._wall_lines = []
        return self._wall_lines
    
    @property
    def sources(self):
        if self._sources is None:
            self._sources = {labels.SOURCES_NM: [],
                             labels.SOURCES_XRAY: [],
                             labels.SOURCES_CT: []}
        return self._sources
            
    
    def set_callbacks(self):
        event = self.view.toolbar.EVENT_TOOLBUTTON_CLICK
        self.view.toolbar.connect(self, event, self.toolbar_cbk)
        
    def toolbar_cbk(self, item):
   
        
        if item == Toolbar.PYSHIELD:
            self.show_dosemap()
            
        if item == Toolbar.RESET:
            self.view.resetZoom()
            
        
    def clear(self):
        self.view.clear()
        self.set_floorplan()
        
    def add_walls(self):
        for wall in self.model.walls:
            self.add_wall(wall)

    def add_wall(self, wall):
        line = WallLine(wall=wall, 
                        pixel_size_cm=self.mouse.pixelSizeCM(),
                        scale=self.view.viewScale(),
                        shieldings=self.model.shieldings)
                        
        
        self.wall_lines.append(line)
        
        self.view.addItem(line)
        
    def add_source(self, source, legacy=True):
        # point = self.cm_to_pixel_point(source.position)
        
        # if legacy:
        #     height = self.view.canvas().size().height()
        #     point.setY(height-point.y())
        psize = self.model.floorplan.geometry.pixel_size_cm
        if source.label == labels.SOURCES_NM:
            gsource = GraphicsSourceNM(source, pixel_size_cm=psize,
                                       scale=self.view.viewScale())
        elif source.label == labels.SOURCES_CT:
            gsource = GraphicsSourceXray(source, pixel_size_cm=psize,
                                         scale=self.view.viewScale())
        elif source.label == labels.SOURCES_XRAY:
            gsource = GraphicsSourceXray(source, pixel_size_cm=psize,
                                         scale=self.view.viewScale())
        
        self.sources[source.label].append(gsource)
        self.view.addItem(gsource)
        
        
    def add_sources(self):
        for source in [*self.model.sources_nm,
                       *self.model.sources_ct,
                       *self.model.sources_xray]:
            self.add_source(source)
        
    # def cm_to_pixel_point(self, value):
    #     return QPointF(*[vi/self.model.floorplan.geometry.pixel_size_cm\
    #                      for vi in value])
    
    def set_floorplan(self):
        
        floorplan = self.model.floorplan.image
        
        qimage = qimage2ndarray.array2qimage(floorplan)
        
        self.view.addPixmap(QPixmap.fromImage(qimage), 1)
 
    def show_dosemap(self):
        dosemap = Dosemapper().get_dosemap(model)
        dosemap = np.flipud(dosemap)
        self.set_dosemap(dosemap)
        self.plot_contours()
        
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
      
        return color_dosemap[:,:, :3]
    
        
    def set_dosemap(self, dosemap=None):
        if dosemap is None: return
        
        self.dosemap = dosemap
        shape = self.model.floorplan.image.shape[0:2]
        self.resized_dosemap = resize_array(dosemap, shape)
        self.color_dosemap = self.get_dosemap_in_color(self.resized_dosemap)
        
        qdosemap = qimage2ndarray.array2qimage(self.color_dosemap)

        
        self.view.addPixmap(QPixmap.fromImage(qdosemap), 0.5)
                
    def plot_contours(self):
        levels = [0.1, 0.3, 1.0, 3.0, 10]
        dosemap = self.resized_dosemap
        contours = {li: find_contours(dosemap, li) for li in levels}
        redPen = QPen(Qt.red, 5, Qt.DashLine)
        
        painter = QPainter(self.view.canvas())
        painter.setPen(redPen)
        for level, cs in contours.items():
            for csi in cs:
                for i in range(0, len(csi-1)-1):
                    p1 = QPointF(csi[i][1], csi[i][0])
                    p2 = QPointF(csi[i+1][1], csi[i+1][0])
                    painter.drawLine(p1, p2)
        painter.end()
        
        self.view.update_canvas()
        

class FloorplanView(QGraphicsView):
    _canvas = None
    _items = None
    _zoomRect = None
    def __init__(self, scene=None, toolbar=None):        
        if scene is None:
            scene = QGraphicsScene()
        
        super().__init__(scene)        
        if toolbar is None:
            toolbar = Toolbar()
        self.toolbar = toolbar
        self.setRenderHint(QPainter.HighQualityAntialiasing)
        
    def canvas(self):
        return self._canvas
    
    def update_canvas(self):
        pixmap = self._canvas
        self._canvas = None
        self.addPixmap(pixmap)
        
    def zoomRect(self):
        if self._zoomRect is None:
            self._zoomRect = self.scene().itemsBoundingRect()                
        return self._zoomRect
    
    def setZoomRect(self, rect):
        
        self._zoomRect = rect
        self.fit_view()
        
    def resetZoom(self):
        self._zoomRect = None
        self.fit_view()
        
    def viewScale(self):
        pixel_height = self.frameSize().height()
        graphics_height = self.zoomRect().height()
        
        return graphics_height / pixel_height

    
    def scaleItems(self):
        
        for item in self.scene().items():           
            if isinstance(item, PixelObject):        
                item.setScale(self.viewScale())
        
    def resizeEvent(self, *args):
        
        self.fit_view()
        
        super().resizeEvent(*args)
        
    def addItem(self, item):        
        self.items().append(item)
        self.scene().addItem(item)
                    
    def addPixmap(self, pixmap, alpha=1):
        if self._canvas is None:
            pixmap_item = QGraphicsPixmapItem(pixmap)
            pixmap_item.setZValue(-1)            
            self._canvas = pixmap            
        else:            
            painter = QPainter(self.canvas())
            painter.setOpacity(alpha)
            painter.drawPixmap(QPoint(0, 0), pixmap)
            pixmap_item = QGraphicsPixmapItem(self.canvas())
            pixmap_item.setZValue(-1)            
        self.scene().addItem(pixmap_item)
        self.fit_view()
    
    def fit_view(self):        
        self.scaleItems()
        self.fitInView(self.zoomRect(), Qt.KeepAspectRatio)
          
    def clear(self):        
        self.scene().clear()
        self._zoomRect = None
        self._canvas = None
        self._items = None
        
    # def set_floorplan(self, np_floorplan=None):
    #     self.clear()
        
    #     np_floorplan = self._np_floorplan if np_floorplan is None else np_floorplan
        
    #     self._np_floorplan = prepare_np_array(np_floorplan)
        
    #     print(self._np_floorplan.shape)
        
    #     q_floorplan = numpy_array_to_qimage(self._np_floorplan)
        
    #     self.pixmap_overlay = QPixmap(q_floorplan.size())
    #     painter = QPainter(self.pixmap_overlay)
    #     print(q_floorplan.size())
    #     painter.drawImage(QPoint(0, 0), q_floorplan)
        
    #     self.scene.addPixmap(self.pixmap_overlay)
        
        
    
        
        
    
        
    
            
        

        # self.pixmap_floorplan = QImage('floorplan.png')
        # self.image_item = self.scene.addPixmap(QPixmap.fromImage(self.pixmap_floorplan))
        
        # self.view = QGraphicsView(self.scene)
        
        # #self.setCentralWidget(self.view)
        # self.layout.addWidget(self.view)
       
        
        # self.layout.addWidget(self.button)
        # self.setLayout(self.layout)

        # # Connect the mouse press and mouse move events to the relevant methods
        # self.view.mousePressEvent = self.mousePressEvent
        # self.view.mouseMoveEvent = self.mouseMoveEvent
        # self.view.mouseReleaseEvent = self.mouseReleaseEvent

        # # Keep track of whether the first point has been selected yet
        # self.first_point_selected = False

        # # Store the last line that the mouse hovered over
        # self.last_hovered_line = None
        # self.lines = []
        # self.view.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)




if __name__ == '__main__':
    
    app = QApplication([])
    
    
    project = '../example_projects/SmallProject/project.zip'

    model = Model.load_from_project_file(project)
    window = QMainWindow()
    
    view = FloorplanView()
    contr = FloorplanController(model=model, view=view)
    window.addToolBar(view.toolbar)
    #widget = contr.view
    window.setCentralWidget(view)
    
    
   
    
    
    

    
    window.show()
    app.exec_()
