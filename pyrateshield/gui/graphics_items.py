# -*- coding: utf-8 -*-
"""
Created on Wed Jul 19 15:25:31 2023

@author: r757021
"""
import numpy as np
import math
from PyQt5.QtWidgets import  (QGraphicsEllipseItem, QGraphicsPathItem,  
                              QGraphicsPolygonItem, QGraphicsLineItem,
                              QGraphicsRectItem, QGraphicsPixmapItem)

from PyQt5.QtGui import QPen, QPainterPath, QPolygonF, QBrush, QColor, QPixmap, QImage
from PyQt5.QtCore import Qt, QPointF,  QRectF,  QSizeF, QLineF, QObject

from matplotlib.colors import LogNorm
from matplotlib.cm import get_cmap
from skimage.measure import find_contours
from pyrateshield import labels
from pyrateshield.model_items import Wall
from copy import copy
from pyrateshield.gui.legend import Legend

LINE_WIDTH = 'line_width'
LINE_COLOR = 'line_color'
FACE_COLOR = 'face_color'
SIZE       = 'size'
ZVALUE     = 'zvalue'

def numpy_array_to_qimage(numpy_array):
    print(numpy_array.dtype)
    if len(numpy_array.shape) == 3:
        height, width, channel = numpy_array.shape
    else:
        height, width = numpy_array.shape
        channel = 1
    print(height, width, channel)
    # Create a QImage from the numpy array
    if channel == 3:
        qformat = QImage.Format_RGB888
    elif channel == 4:
        qformat= QImage.Format_RGBA8888
    elif channel == 1:
        qformat = QImage.Format_Grayscale8
        
    qimage = QImage(numpy_array.data, 
                    width, height, width * channel, qformat)
    return qimage


class DosemapPixmap(QGraphicsPixmapItem):
    _floorplan_size = None
    _dosemap = None
    ZVALUE = -1
    _legend = None
    def __init__(self, model=None, 
                       style=None):
                       
        
        super().__init__()
        if style is None:
            raise ValueError
        self.setZValue(self.ZVALUE)   
        self.style = style             
        self.setModel(model)
        
        self.set_callbacks()
        
    def legend(self):
        if self._legend is None:
            self._legend = Legend(model=self.style)
        return self._legend
         
    def setModel(self, model):
        self.model = model
        self.model.update_event.connect(self.model_update)
        self.updatePixmap()
        
    def set_callbacks(self):        
        self.style.update_event.connect(self.style_update)
     
    def model_update(self, event_data):
        label, src, old_value, new_value = event_data
        if label == labels.RESULT: 
            self.updatePixmap()
        
    def style_update(self, event_data):
        label, src, old_value, new_value = event_data
        self._legend = None
        if label == labels.CONTOUR_LINES:
            self.updateContourLines()
        else:
            self.updatePixmap()

    def floorplanSize(self):
        return self.scene().floorplan().pixmap().size()
            
    def coloredDosemap(self):
        scale = LogNorm(self.style.vmin, self.style.vmax, clip=True)
        dosemap = np.flipud(self.model.result)
        log_dosemap = scale(dosemap)
        log_dosemap = np.ma.getdata(log_dosemap)
        
        cmap = self.getCmap()
        color_dosemap = (cmap(log_dosemap) * 255)
        color_dosemap = color_dosemap.astype(np.uint8)
        return color_dosemap
            
    def updatePixmap(self):
        if self.model is None: return
        if self.style is None: return
        if self.model.result is None: return
        self.scene().removeContours()
        
        
        if self.model.result is None:
            pixmap = QPixmap()            
        else:
            dosemap_color = self.coloredDosemap()
            qdosemap = numpy_array_to_qimage(dosemap_color)
        
            pixmap = QPixmap.fromImage(qdosemap)
            pixmap = pixmap.scaled(self.floorplanSize())
            self.add_contours()
        self.setPixmap(pixmap)
            
    
    def getCmap(self):
        cmap = copy(get_cmap(self.style.cmap_name))        
        alphas = np.linspace(0, 1, cmap.N)
        cmap._init()
        cmap._lut[:len(alphas), -1] = alphas            
        cmap.set_under(alpha=0)
        return cmap
    
    

    def add_contours(self):    
        if self.scene() is None: return
        if self.model.result is None: return
        
        self.scene().removeContours()
        
        dosemap = np.flipud(self.model.result)
        
        
        styles = self.style.contour_lines
        
        alpha = round(self.style.alpha * 255)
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
                                          alpha=alpha,
                                          floorplan_size=self.floorplanSize())
            #contour.setParent(self)
            self.scene().addItem(contour)
        
            
            


class FloorplanPixmap(QGraphicsPixmapItem):
    ZVALUE = -2
    def __init__(self, *args, model=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.model = model
        self.setZValue(self.ZVALUE)
        self.set_callbacks()
        self.updatePixmap()
        
    def set_callbacks(self):
        self.model.update_event.connect(self.model_update)
    
    def model_update(self, event_data):
        label, src, old_value, new_value = event_data
        if label == labels.IMAGE:
            self.updatePixmap()
   
    def updatePixmap(self):
        if self.model is None: return
        qimage = numpy_array_to_qimage(self.model.image)
        self.setPixmap(QPixmap.fromImage(qimage))
    
     
        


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
            self.__pen.setStyle(Qt.DotLine)
            
            
        return self.__pen
        
    def setPoint(self, point):        
        self.rect.setBottomRight(point)
        self.setPolygon(self.poly())
        


class GraphicsItem(QObject):
    _highlighted            = False
    _pixel_size_cm          = 1
    
    
    _style                  = {}
    _highlight_style        = {}
    _select_style           = {}
    
    _highlightable          = True
    _selectable             = True
    _movable                = True
    _send_position_change   = True
    _accept_hover           = True
    _ignore_transformations = True
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
      
        self.setFlag(self.ItemIsSelectable, self._selectable)
        self.setFlag(self.ItemIsMovable, self._movable)
        self.setFlag(self.ItemSendsScenePositionChanges, self._send_position_change)
        self.setAcceptHoverEvents(self._accept_hover)
        self.setFlag(self.ItemIgnoresTransformations, self._ignore_transformations)
        self.updateStyle()
       
    def zoomFactor(self):
        try:
            return self.scene().views()[0].zoomFactor()
        except:
            return 1
        
    def isHighlighted(self):
        return self._highlighted
    
    def setHighlighted(self, highlighted):
        if self._highlighted != highlighted and self._highlightable:
            self._highlighted = highlighted
            self.updateStyle()
            
    def hoverEnterEvent(self, event):
        if self._highlightable:
            self.setHighlighted(True)
    
    def hoverLeaveEvent(self, event):
        if self._highlightable:
            self.setHighlighted(False)
                    
    def pointsToSceneUnits(self, points):
        if self.scene() is None:
            return points
        else:
            return self.scene().pointsToSceneUnits(points)
            
    def itemChange(self, change, value):
        
        if change == self.ItemSelectedHasChanged:    
            self.updateStyle()
        if change == self.ItemSceneHasChanged:
            self.updateStyle()
        return value
    
    def style_zvalue(self):
        return self.style().get(ZVALUE, 0)
    
    def size(self):
        size = self.pointsToSceneUnits(self.style().get(SIZE, 10))
        return size
    
    def linewidth(self):
        width = self.pointsToSceneUnits(self.style().get(LINE_WIDTH, 0))
        return width 
    
    def linecolor(self):
        color = self.style().get(LINE_COLOR, [0, 0, 0])        
        color = QColor(*color)
        return color
    
    def facecolor(self):
        color = self.style().get(FACE_COLOR, [0, 0, 0])
        color = QColor(*color)
        return color

        
    def style(self):
        if self.isSelected():
            return self._select_style
        elif self.isHighlighted() and self._highlightable:
            return self._highlight_style
        else:
            return self._style
                                           
    def _pen(self):
        pen = QPen()

        pen.setColor(self.linecolor())
        pen.setWidthF(self.linewidth())
        return pen
           
    def _brush(self):
        return QBrush(self.facecolor())
        
    def updateStyle(self):
        self.setZValue(self.style_zvalue())
        
    
            
        
        
class GraphicsModelItem(GraphicsItem):
    _block_updates_from_model  = False
    def __init__(self, model=None, pixel_size_cm=None, **kwargs):                
        self.model = model
        self._pixel_size_cm = pixel_size_cm
        super().__init__(**kwargs)
        self.modelPositionToGraphics()
        self.model.update_event.connect(self.modelUpdate)
      
    def itemChange(self, change, value):          
        if change == self.ItemPositionHasChanged:               
            self.graphicsPositionToModel()      
        return super().itemChange(change, value)                                       

    def pixelSizeCM(self):
        return self._pixel_size_cm
    
    def setPixelSizeCM(self, pixel_size_cm):
        self._pixel_size_cm = pixel_size_cm
        
    def graphicsPositionToModel(self):
        raise NotImplementedError()
        
    def cm_to_pixel_point(self, value):
        return QPointF(*[vi/self.pixelSizeCM() for vi in value])
    
    def pixel_point_to_cm(self, point):
        return [point.x()*self.pixelSizeCM(), point.y()*self.pixelSizeCM()]
    
    def modelUpdate(self, event_data):
        src, label, old_value, value = event_data
        if label in [labels.POSITION, labels.VERTICES, labels.VERTICES_PIXELS]:
            if not self._block_updates_from_model:
                self.modelPositionToGraphics()
    
    def modelPositionToGraphics(self):
        raise NotImplementedError()
        
    
    
        
            
class GraphicsPoint(QGraphicsEllipseItem, GraphicsModelItem):   
    __pen = None
    __brush = None
    
    _style = {SIZE: 20,
              FACE_COLOR: [0, 255, 0, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 1,
              ZVALUE: 5}
    
    _highlight_style = {SIZE: 50,
                  FACE_COLOR: [0, 255, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 1,
                  ZVALUE: 10}
    
    _select_style = {SIZE: 50,
                  FACE_COLOR: [0, 255, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 1,
                  ZVALUE: 20}
    
    
    
    def __init__(self, model=None, pixel_size_cm=1, **kwargs):
        
        super().__init__(model=model, pixel_size_cm=pixel_size_cm, **kwargs)

        
    def drawRect(self):
        return QRectF(QPointF(-self.radius(), -self.radius()),
                      QSizeF(2*self.radius(), 2*self.radius()))
        
    
    def graphicsPositionToModel(self):
        self._block_updates_from_model = True
        cm = self.pixel_point_to_cm(self.pos())        
        self.model.position = cm
        self._block_updates_from_model = False
    
    def modelPositionToGraphics(self):
        self.setPos(self.cm_to_pixel_point(self.model.position))
                    
    def radius(self):
        return  self.size() / 2

    def updateStyle(self):
        super().updateStyle()
        self.setPen(self._pen())
        self.setBrush(self._brush())
        self.setRect(self.drawRect())

class GraphicsSourceNM(GraphicsPoint):
    _style = {SIZE: 10,
              FACE_COLOR: [139, 0, 0, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 2,
              ZVALUE: 5}
    
    _highlight_style = {SIZE: 20,
                  FACE_COLOR: [139, 0, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 2,
                  ZVALUE: 10}
    
    _select_style = {SIZE: 20,
                  FACE_COLOR: [139, 0, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 2,
                  ZVALUE: 20}
    

class GraphicsSourceCT(GraphicsPoint):
    _style = {SIZE: 10,
              FACE_COLOR: [34, 139, 35, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 2,
              ZVALUE: 5}
    
    _highlight_style = {SIZE: 20,
                  FACE_COLOR: [34, 139, 35, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 2,
                  ZVALUE: 10}
                  
    _select_style = {SIZE: 20,
                     FACE_COLOR: [34, 139, 35, 128],
                     LINE_COLOR: [0, 0, 0],
                     ZVALUE: 20}
    

class GraphicsSourceXray(GraphicsPoint):
    _style = {SIZE: 10,
              FACE_COLOR: [34, 34, 139, 128],
              LINE_COLOR: [0, 0, 0],
              ZVALUE: 5}
    
    _highlight_style = {SIZE: 20,
                  FACE_COLOR: [34, 34, 139, 128],
                  LINE_COLOR: [0, 0, 0],
                  ZVALUE: 10}
    
    _select_style = {SIZE: 20,
                  FACE_COLOR: [34, 34, 139, 128],
                  LINE_COLOR: [0, 0, 0],
                  ZVALUE: 20}
    

# class GraphicsCriticalPoint(GraphicsPoint):
#     _style = {RADIUS: 10,
#               FACE_COLOR: [0, 255, 255],
#               LINE_COLOR: [0, 255, 255],
#               LINE_WIDTH: 0}
    
#     _highlight_style = {RADIUS: 20,
#                   FACE_COLOR: [0, 255, 255],
#                   LINE_COLOR: [0, 255, 255],
#                   LINE_WIDTH: 40}
    
#     _select_style = {RADIUS: 20,
#                   FACE_COLOR: [0, 255, 255],
#                   LINE_COLOR: [0, 255, 255],
#                   LINE_WIDTH: 40}
    


class Cross(QGraphicsPolygonItem, GraphicsModelItem):
    _style = {
           
              LINE_COLOR: [238, 75, 43, 128],
              LINE_WIDTH: 3,
              SIZE: 15,
              ZVALUE: 5}
              
    
    _highlight_style = {
                  
                  LINE_COLOR: [238, 75, 43, 128],
                  LINE_WIDTH: 6,
                  SIZE: 30,                
                  ZVALUE: 10}
                 
    
    _select_style = {
                  
                  LINE_COLOR: [238, 75, 43, 128],
                  LINE_WIDTH: 6,
                  SIZE: 30,
                  ZVALUE: 20}
                  
    
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.modelPositionToGraphics()
        self.updateStyle()
        
    def points(self):
        return [[-1, -1],
                [ 1, 1],
                [0, 0],
                [-1, 1],
                [1, -1], 
                [0, 0]]
  

    def width(self):
        return self.size()

    def height(self):
        return self.size()
    
    def _polygon(self):
        w, h = self.width(), self.height()
        
        Xp = [QPointF(xi[0]*w*0.5, xi[1]*h*0.5) for xi in self.points()]
        
        return QPolygonF(Xp)
    
    def graphicsPositionToModel(self):
        self._block_updates_from_model = True
        self.model.position = self.pixel_point_to_cm(self.pos())
        self._block_updates_from_model = False
        
    def modelPositionToGraphics(self):
        self.setPos(self.cm_to_pixel_point(self.model.position))
        
    def updateStyle(self):
        super().updateStyle()
        self.setPen(self._pen())
        self.setPolygon(self._polygon())


class Marker(QGraphicsRectItem, GraphicsItem):
    _style = {SIZE: 10,
              LINE_WIDTH: 2,
              ZVALUE: 3}
         
    _highlight_style = {SIZE: 20,
                        LINE_WIDTH: 2,
                        ZVALUE: 10}
    
    _select_style = {SIZE: 20,
                     LINE_WIDTH: 2,
                     ZVALUE: 20}
    
    def __init__(self, line=None, **kwargs):
        self.line = line
        
        super().__init__(**kwargs)
        

    def _pen(self):
        return QPen(Qt.NoPen)
        
    def otherMarker(self):
        if self is self.line.marker1:
            return self.line.marker2
        elif self is self.line.marker2:
            return self.line.marker1
    
    def isHighlighted(self):
        if self.otherMarker() is None:
            highlight_by_other = False
        else:            
            highlight_by_other = self.otherMarker()._highlighted\
                or self.otherMarker().isSelected()
    
        return super().isHighlighted() or highlight_by_other
    
    def setHighlighted(self, highlighted):
        super().setHighlighted(highlighted)        
        self.otherMarker().updateStyle()
               
    def _rect(self):
        return QRectF(-0.5*self.size(), -0.5*self.size(), 
                      self.size(), self.size())
    
    def facecolor(self):
        color = self.line.linecolor()    
        color.setAlpha(128)
        return color
    
    def linecolor(self):
        return self.line.linecolor()
    
    def itemChange(self, change, value):        
        if change == self.ItemPositionHasChanged:
            self.line.update_pos()
            self.line.graphicsPositionToModel()
        elif change == self.ItemSelectedHasChanged: 
            if not self.isSelected():
                self.setHighlighted(False)
            self.updateStyle()
            self.otherMarker().updateStyle()
            
        return super().itemChange(change, value)
    
    def updateStyle(self):    
        super().updateStyle()
        self.setBrush(self._brush())
        self.setRect(self._rect())    
        self.setPen(self._pen())        
        

   
class GraphicsLine(QGraphicsLineItem, GraphicsModelItem):

    
    _style = {LINE_WIDTH: 2,
              LINE_COLOR:  [0, 0, 139],
              ZVALUE: 0}
    
    # _highlight_style = {LINE_COLOR:  [0, 255, 0],                        
    #                     LINE_WIDTH: 0}
    
    
    # _select_style = {LINE_COLOR:  [0, 0, 139],                     
    #                  LINE_WIDTH: 0,
    #                  ZVALUE: 0}
    
    _pixel_size_cm = 1
    marker1 = None
    marker2 = None
    
    _selectable = False
    _movable = False
    _highlightable = False
    _ignore_transformations = False
    
    def __init__(self, model=None,  pixel_size_cm=1, **kwargs):  
        
        
        super().__init__(model=model, pixel_size_cm=pixel_size_cm, **kwargs)
        self.create_markers()
        
    
        self.modelPositionToGraphics()
        self.updateStyle()
        self.marker1.setVisible(self.isVisible())
        self.marker2.setVisible(self.isVisible())
        
    def create_markers(self):        
        self.marker1 = Marker(line=self)
        self.marker2 = Marker(line=self)
        
    def updateLineStyle(self):       
        self.setPen(self._pen())
    
    def update_pos(self):
        self.setLine(self._line())
        
    def setVisible(self, visible):
        super().setVisible(visible) 
        if self.marker1 is not None:
            self.marker1.setVisible(visible)
        if self.marker2 is not None:
            self.marker2.setVisible(visible)
  
    def itemChange(self, change, value):
        if change == self.ItemSceneChange:
            if value is None:
                self.scene().removeItem(self.marker1)
                self.scene().removeItem(self.marker2)
            else:
                value.addItem(self.marker1)
                value.addItem(self.marker2)
            self.updateStyle()
        return super().itemChange(change, value)
            
    
    def updateStyle(self):
        super().updateStyle()
        self.setPen(self._pen())   
        if self.marker1 is not None:
            self.marker1.updateStyle()
        if self.marker2 is not None:
            self.marker2.updateStyle()
    
    def length(self):
        dp = self.marker1.pos() - self.marker2.pos()
        return math.sqrt(dp.x()**2 + dp.y()**2)

    def _line(self):      
        p1 = self.marker1.pos()
        p2 = self.marker2.pos()
 
        return QLineF(p1, p2)
    
        
class GraphicsWall(GraphicsLine):   
    
    def __init__(self, model=None, pixel_size_cm=1):
        super().__init__(model=model, pixel_size_cm=pixel_size_cm)
        
        
        self.shieldings().styleChanged.connect(self.updateStyle)
        self.model.parent().shieldingChanged.connect(self.updateStyle)
        
    def graphicsPositionToModel(self):  
        self._block_updates_from_model = True
        vertices = [self.pixel_point_to_cm(self.marker1.pos()),
                    self.pixel_point_to_cm(self.marker2.pos())]   
        
        self.model.vertices = vertices
        self._block_updates_from_model = False
        
    
    def modelPositionToGraphics(self):       
        p1 = self.cm_to_pixel_point(self.model.vertices[0])
        p2 = self.cm_to_pixel_point(self.model.vertices[1])
        if self.marker1 is not None:
            self.marker1.setPos(p1)
        if self.marker2 is not None:
            self.marker2.setPos(p2)
        
    
    def linecolor(self):
        color = self.shielding().color
        if isinstance(color, str):
            color = QColor(self.shielding().color)
        elif isinstance(color, (tuple, list)):
            color =  QColor(*self.shielding().color)
        return color
    
    def linewidth(self):
        width = self.pointsToSceneUnits(self.shielding().linewidth) / self.zoomFactor()
        return width
        
    def shieldings(self):             
        return self.model.parent().parent().shieldings
    
    def shielding(self):       
        for item in self.shieldings().items:                      
            if item.name == self.model.shielding:
                return item
        return self.shieldings()[0]
    
    
    
          
class PixelSizeMarker(Marker):
    _style = {SIZE: 10,
              LINE_WIDTH: 2,
              ZVALUE: 3}
         
    _highlight_style = {SIZE: 20,
                        LINE_WIDTH: 2,
                        ZVALUE: 10}
    
    _select_style = _style
    
    _highlightable = False
    
    def facecolor(self):
        color = self.line.linecolor()    
        color.setAlpha(64)
        return color
    
    def _pen(self):
        pen = QPen()
        pen.setColor(self.linecolor())
        pen.setWidth(0)
        pen.setStyle(Qt.DotLine)
        return pen
    
    
class PixelSizeLine(GraphicsLine):    
    _pixel_size_cm = 1    
    
    def graphicsPositionToModel(self):
        vertices_pixels = [[self.marker1.pos().x(), self.marker1.pos().y()],
                           [self.marker2.pos().x(), self.marker2.pos().y()]]
        
        self._block_updates_from_model = True
        self.model.vertices_pixels = vertices_pixels
        self._block_updates_from_model = False
        
    def modelPositionToGraphics(self):       
        p1 = QPointF(*self.model.vertices_pixels[0])
        p2 = QPointF(*self.model.vertices_pixels[1])
        
        if self.marker1 is not None:
            self.marker1.setPos(p1)
        if self.marker2 is not None:
            self.marker2.setPos(p2)
    def create_markers(self):
        self.marker1 = PixelSizeMarker(line=self)
        self.marker2 = PixelSizeMarker(line=self)
        
    

        
    # def _line(self):
    #      p1 = QPointF(*self.model.vertices_pixels[0])
    #      p2 = QPointF(*self.model.vertices_pixels[1])
    #      return QLineF(p1, p2)


    
class GraphicsContourItem(QGraphicsPathItem, GraphicsItem):
    _selectable = False
    _highlightable = False
    _movable = False
    _ignore_transformations = False
    
    def __init__(self, dosemap, level=1, line_style='solid', line_color='red',
                 line_width=0, alpha=255, floorplan_size=None):
        
        self.alpha = alpha
        self.dosemap = dosemap
        self.level = level
        self.floorplan_size = floorplan_size
        self._line_style = line_style
        self._line_width = line_width        
        self._line_color = line_color
        super().__init__()
        self.setPath(self.path())
        self.updateStyle()
                      
    def updateStyle(self):
        self.setPen(self._pen())
        

        
        
        
    def linecolor(self):
        if isinstance(self._line_color, (list, tuple)):
            color = QColor(*self._line_color)
        else:
            color = QColor(self._line_color)
            
        color.setAlpha(self.alpha)
        return color
        
    def linestyle(self):
        line_style = self._line_style
        if line_style == 'dashed':
            line_style = Qt.DashLine
        elif line_style == 'solid':
            line_style = Qt.SolidLine
        elif line_style == 'dashdot':
            line_style = Qt.DashDotLine
        elif line_style == 'dotted':
            line_style = Qt.DotLine
        return line_style
    
               
    def lineWidth(self):
        width = self.pointsToSceneUnits(self._line_width) / self.zoomFactor()
   
        return width

    def _pen(self):                    
        pen = QPen(self.linecolor(), self.lineWidth(), self.linestyle())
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
        sx = self.floorplan_size.width()
        sy = self.floorplan_size.height()
        scale_x = sx / self.dosemap.shape[1]
        scale_y = sy / self.dosemap.shape[0]
        
        for np_contour in self.np_contours():
            points = [QPointF(pi[1]*scale_x, pi[0]*scale_y) for pi in np_contour]
            polygon = QPolygonF(points)
            polygons += [polygon]
        return polygons
    
    