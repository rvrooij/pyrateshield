# -*- coding: utf-8 -*-
"""
Created on Wed Jul 19 15:25:31 2023

@author: r757021
"""
from PyQt5.QtWidgets import  (QGraphicsEllipseItem, QGraphicsPathItem,  
                              QGraphicsPolygonItem, QGraphicsLineItem,
                              QGraphicsRectItem, QGraphicsPixmapItem)

from PyQt5.QtGui import QPen, QPainterPath ,     QTransform, QPolygonF, QBrush, QColor, QPixmap
from PyQt5.QtCore import Qt, QPointF,  QRectF,  QSizeF, QLineF, pyqtSignal, QObject
from pyrateshield.floorplan_and_dosemap import MeasuredGeometry
import math

from skimage.measure import find_contours
from pyrateshield import labels
from pyrateshield.model_items import Wall
import qimage2ndarray

LINE_WIDTH = 'line_width'
LINE_COLOR = 'line_color'
FACE_COLOR = 'face_color'
RADIUS = 'radius'
MARKER_COLOR = 'marker_face_color'

MARKER_SIZE = 'marker_size'

class FloorplanPixmap(QGraphicsPixmapItem):
    
    def setArray(self, array):
        qimage = qimage2ndarray.array2qimage(array)
        pixmap = QPixmap.fromImage(qimage)
        self.setPixmap(pixmap)
  
    def setPixmap(self, pixmap):
    
        super().setPixmap(pixmap)
        if self.scene() is not None:
            size = pixmap.size()
            scene_rect = QRectF(0, 0, size.width(), size.height())
            self.scene().setSceneRect(scene_rect) 
            
            
            
class PixelItem(QObject):
    _highlighted = False
    _pixel_size_cm = 1
 
    def __init__(self, pixel_size_cm=1):
        super().__init__()
      
        self._pixel_size_cm = pixel_size_cm
        
        
        self.setFlag(self.ItemIsSelectable, True)
        self.setFlag(self.ItemIsMovable, True)
  
            
        
    def isHighlighted(self):
        return self._highlighted
    
    def setHighlighted(self, highlighted):
        if self._highlighted != highlighted:
            self._highlighted = highlighted
            self.updateStyle()
            
    
    def viewScale(self):
        if self.scene() is None:
            return 1
        else:
            return self.scene().views()[0].viewScale()
    
    
                
        # if not visible:
        #     self._highlighted = False
        #     self._selected = False
        
    def pixelSizeCM(self):
        return self._pixel_size_cm
    
    def setPixelSizeCM(self, pixel_size_cm):
        self._pixel_size_cm = pixel_size_cm
     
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
        if self.isSelected():
            self.setZValue(20)
        elif self.highlighted():
            self.setZValue(10)
        else:
            self.setZValue(0)
                                    
    def hoverEnterEvent(self, event):
        self.setHighLighted(True)
    
    def hoverLeaveEvent(self, event):
        self.setHighLighted(False)
        
    
        
        
    def itemChange(self, change, value):
       
        if change == self.ItemPositionHasChanged:    
            #if self.scene() is not None and not self.scene().views()[0].mouseButtonDown:
                                             
                cm = self.pixel_point_to_cm(value)
                
                self.model.position = cm
        elif change == self.ItemSelectedHasChanged:
            if self.isSelected():
                self.setZValue(100)
            else:
                self.setZValue(1)
            
            self.updateStyle()
        
        return value
            
    # def select(self, selected): 
    #     if selected != self.isSelected():
    #         self.setSelected(selected)
            
           
           
           
                
    #         self.updateZValue()            
    #         self.updateStyle()
 
                
    def updateStyle(self):
        pass
            
class GraphicsPoint(QGraphicsEllipseItem, PixelItem):
 
   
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
    
    def __init__(self, model=None, pixel_size_cm=1):  
        
        self.model = model        

    
        QGraphicsEllipseItem.__init__(self)
        PixelItem.__init__(self, pixel_size_cm=pixel_size_cm)
        
        self.setFlag(self.ItemSendsScenePositionChanges, True)

        
        self.setPos(self.cm_to_pixel_point(self.model.position))
        
        
        
        self.setPen(self._pen())
        self.setBrush(self._brush())    
        self.setAcceptHoverEvents(True)
        self.model.update_event.connect(self.model_updated)
        self.updateStyle()
        
    def model_updated(self, event_data):
        src, label, old_value, value = event_data
        if label == labels.POSITION:
            self.setRect(self.drawRect())
    
                                
    def radius(self):
        radius =  self.style()[RADIUS] 
        return radius
        
    def drawRect(self):
        return QRectF(QPointF(-self.radius(), -self.radius()),
                      QSizeF(2*self.radius(), 2*self.radius()))
     
    def updateStyle(self):
        self.setRect(self.drawRect())
        self.setScale(self.viewScale())
        
            
    def style(self):
        if self.isSelected():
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
        
    def setPoint(self, point):
        
        self.rect.setBottomRight(point)
        self.setPolygon(self.poly())
        

class Marker(QGraphicsRectItem, PixelItem):
    _style = {MARKER_SIZE: 10}
              
    
    _highlight_style = {MARKER_SIZE: 20}
    

    _select_style = {MARKER_SIZE: 20}
    
    _highlighted = False
    
    _color = QColor(*[255, 0, 0])
    
    def __init__(self, parent_line=None):
        PixelItem.__init__(self)
        QGraphicsRectItem.__init__(self)
        
        
        self.parent_line = parent_line
        self.setAcceptHoverEvents(True)
        self.setFlag(self.ItemIsSelectable, True)
        self.setFlag(self.ItemIsMovable, True)
        self.setFlag(self.ItemSendsScenePositionChanges, True)
        
    def setVisible(self, visible):
        super().setVisible(self.parent_line.isVisible())
        
    def updateZValue(self):
        self.setZValue(self.parent_line.zValue())
        
    def otherMarker(self):
        if self == self.parent_line.marker1:
            return self.parent_line.marker2
        elif self == self.parent_line.marker2:
            return self.parent_line.marker1
        
    def itemChange(self, change, value):
       
        
        if change == self.ItemSelectedHasChanged:
            
            self.updateStyle()
        elif change == self.ItemPositionHasChanged:
            # if self.scene() is not None and not self.scene().views()[0].mouseButtonDown:
                self.parent_line.markerHasMoved(self)
        return value
                   
    def color(self):
        return self._color
    
    def setColor(self, color):
        self._color = color
        self.updateStyle()
        
    def markerSize(self):
        if self.isSelected():
            size = self._select_style[MARKER_SIZE]
        elif self.isHighlighted() or self.otherMarker().isSelected()\
            or self.otherMarker().isHighlighted():
            size = self._highlight_style[MARKER_SIZE]
        else:
            size = self._style[MARKER_SIZE]
        
        return size * self.viewScale()
        
    
    
    def hoverEnterEvent(self, event):
        self.setHighlighted(True)
       
        
    def hoverLeaveEvent(self, event):
        self.setHighlighted(False)
      
        
        
    def updateStyle(self, update_other_marker = True):
        marker_size = self.markerSize()
   
        rect = QRectF(QPointF(-0.5*marker_size, -0.5*marker_size),
                      QSizeF(marker_size, marker_size))
        
        self.setRect(rect)
        
        self.setBrush(QBrush(self.color()))  # Set the fill color
        self.setPen(QPen(self.color()))     # Set the outline color
        
        if update_other_marker:
            self.otherMarker().updateStyle(update_other_marker=False)



        
class GraphicsLine(QGraphicsLineItem, PixelItem):

    
    _style = {LINE_WIDTH: 0,
              LINE_COLOR:  [0, 255, 0]}
    
    _highlight_style = {LINE_COLOR:  [0, 255, 0],                        
                        LINE_WIDTH: 0}
    
    
    _select_style = {LINE_COLOR:  [0, 255, 0],                     
                     LINE_WIDTH: 0}
    
    _pixel_size_cm = 1
    
    def __init__(self, model=None,  pixel_size_cm=1):
        if model is None:
            model = Wall()
        self.model = model

        PixelItem.__init__(self, pixel_size_cm=pixel_size_cm)
        QGraphicsLineItem.__init__(self, 0, 0, 0, 0)#, pixel_size_cm=pixel_size_cm)
        
        # self.setAcceptHoverEvents(True)
        
        # Create the polygon items for the markers
        self.marker1 = Marker(self)
        self.marker2 = Marker(self)
        
        self.model.update_event.connect(self.updateLine)
        self.updateLine()
        self.updateMarkers()
        
        
    def setVisible(self, visible):

        super().setVisible(visible)
 
        self.marker1.setVisible(visible)
        self.marker2.setVisible(visible)
    
    def markerHasMoved(self, marker):
        cm = self.pixel_point_to_cm(marker.pos())
        if marker == self.marker1:
            self.model.set_vertex(0, cm)
        elif marker == self.marker2:
            self.model.set_vertex(1, cm)
    
    def markerHighlightHasChanged(self, marker):
        if marker == self.marker1:
            self.marker2.setHighLighted(marker.isHighlighted())
        elif marker == self.marker2:
            self.marker1.setHighLighted(marker.isHighlighted())
            
            
    def markerSelectionChanged(self, marker):
        if marker == self.marker1:
            self.marker2.setHighLighted(marker.isSelected())
        elif marker == self.marker2:
            self.marker1.setHighLighted(marker.isSelected())

    def updateLine(self):  
         self.setPen(self._pen())
         self.setLine(self._line())
         
         self.setLine(self._line())
         self.updateMarkers()

    def containsItem(self, item):
         return item in (self.marker1, self.marker2, self)
     
    def updateHighLight(self):
        self.updateLine()
        self.updateMarkers()

    def style(self):
        if self.isSelected():
            return self._select_style
        elif self._highlighted:
            return self._highlight_style
        else:
            return self._style
    
    def color(self):
        if self.isSelected():
            color = self._select_style[LINE_COLOR]
        elif self.isHighlighted():
            color = self._highlight_style[LINE_COLOR]
        else:
            color = self._style[LINE_COLOR]
            
        return QColor(*color)
        
    def lineWidth(self):

        if self.isSelected():
            line_width = self._select_style[LINE_WIDTH]
        elif self.isHighlighted():
            line_width = self._highlight_style[LINE_WIDTH]
        else:
            line_width = self._style[LINE_WIDTH]
        line_width = line_width * self.viewScale()

        return line_width
            
    def _pen(self):     
    
        pen = QPen()

        pen.setWidthF(self.lineWidth())        
        pen.setColor(self.color())    
        return pen
    
    def updateStyle(self):
        
        self.updateLine()
        self.updateMarkers()
    
                        
    def updateMarkers(self):
        self.marker1.setPos(self.line().p1())
        self.marker2.setPos(self.line().p2())
        for marker in self.marker1, self.marker2:
            marker.setColor(self.color())
            
            marker.updateStyle()
        
class WallLine(GraphicsLine):    
    def __init__(self, model=None, pixel_size_cm=1):

        super().__init__(model=model, pixel_size_cm=pixel_size_cm)
        
        self.model.update_event.connect(self.model_updated)
        self.shieldings().styleChanged.connect(self.color_changed)
        self.model.parent().shieldingChanged.connect(self.color_changed)
        
    def color(self):
        color = self.shielding().color
        
        if isinstance(color, str):
            return QColor(self.shielding().color)
        elif isinstance(color, (tuple, list)):
            return QColor(*self.shielding().color)
    
    def lineWidth(self):
        return self.shielding().linewidth * self.viewScale()
        
    def shieldings(self):             
        return self.model.parent().parent().shieldings
    
    def shielding(self):       
        for item in self.shieldings().items:                      
            if item.name == self.model.shielding:
                return item
        return self.shieldings()[0]
    
    def color_changed(self, shielding):    
        if shielding is self.shielding():
            self.updateStyle()
            
    def model_updated(self, event_data):
        src, label, old_value, value = event_data
        if label == labels.VERTICES:
            self.updateStyle()
    
    
    def _line(self):      
        p1 = self.cm_to_pixel_point(self.model.vertices[0])
        p2 = self.cm_to_pixel_point(self.model.vertices[1])
        return QLineF(p1, p2)
          
  
        
        
class PixelSizeLine(GraphicsLine):
    
    _style = {LINE_WIDTH: 0,
              LINE_COLOR:  [0, 255, 255],
              MARKER_COLOR: [0, 255, 255]}
    
    _highlight_style = {LINE_COLOR:  [0, 255, 255],                        
                        LINE_WIDTH: 0,
                        MARKER_COLOR: [0, 255, 255]}
    
    
    _select_style = {LINE_COLOR:  [0, 255, 0],                     
                     LINE_WIDTH: 0,
                     MARKER_COLOR: [0, 255, 255]}
    
    
    _pixel_size_cm = 1    
    
    def markerHasMoved(self, marker):
     
        cm = [marker.pos().x(), marker.pos().y()]
        if marker == self.marker1:
            self.model.set_vertex_pixels(0, cm)
        elif marker == self.marker2:
            self.model.set_vertex_pixels(1, cm)
    

        
    def _line(self):
         p1 = QPointF(*self.model.vertices_pixels[0])
         p2 = QPointF(*self.model.vertices_pixels[1])
         return QLineF(p1, p2)


    
class GraphicsContourItem(QGraphicsPathItem):
    def __init__(self, dosemap, level=1, line_style='solid', line_color='red',
                 line_width=0):
        self.dosemap = dosemap
        self.level = level
        self.line_style = line_style
        self._line_width = line_width
        self.line_color = line_color
        super().__init__(self.path())
        self.updateStyle()
                      
    def updateStyle(self):
        self.setPen(self._pen())
        
    def itemChange(self, change, value):
        if change == self.ItemSceneHasChanged:
            self.updateStyle()
        return value
    
    def viewScale(self):
        if self.scene() is None:
            return 1
        else:
            return self.scene().views()[0].viewScale()
        
    def lineWidth(self):
        width = self._line_width * self.viewScale()
   
        return width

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
            
        pen = QPen(QColor(self.line_color), self.lineWidth(), line_style)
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