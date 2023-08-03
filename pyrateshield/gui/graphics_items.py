# -*- coding: utf-8 -*-
"""
Created on Wed Jul 19 15:25:31 2023

@author: r757021
"""
from PyQt5.QtWidgets import  (QGraphicsEllipseItem, QGraphicsPathItem,  
                              QGraphicsPolygonItem, QGraphicsLineItem,
                              QGraphicsRectItem, QGraphicsPixmapItem)

from PyQt5.QtGui import QPen, QPainterPath, QPolygonF, QBrush, QColor, QPixmap
from PyQt5.QtCore import Qt, QPointF,  QRectF,  QSizeF, QLineF, QObject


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
WIDTH = 'width'
HEIGHT = 'height'
THICKNESS = 'thickness'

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
            
class GraphicsItem(QObject):
    _highlighted = False
    _pixel_size_cm = 1
    _highlighted = False
    
    _style = None
    _highlight_style = None
    _select_style = None
    
    _selectable = True
    _movable = True
    _send_position_change = True
    _accept_hover = True
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
      
        self.setFlag(self.ItemIsSelectable, self._selectable)
        self.setFlag(self.ItemIsMovable, self._movable)
        self.setFlag(self.ItemSendsScenePositionChanges, self._send_position_change)
        self.setAcceptHoverEvents(self._accept_hover)
        
        # self.updateStyle()
    
    def isHighlighted(self):
        return self._highlighted
    
    def setHighlighted(self, highlighted):
        if self._highlighted != highlighted:
            self._highlighted = highlighted
            self.updateStyle()
    
    
    def itemChange(self, change, value):
        
        if change == self.ItemSelectedHasChanged:
            self.updateZValue()
            self.updateStyle()
        return value
    
    def linewidth(self):
        width = self.style().get(LINE_WIDTH, 0)
        return width * self.viewScale()
    
    def linecolor(self):
        color = self.style().get(LINE_COLOR, [0, 0, 0])        
        color = QColor(*color)
        #color.setAlpha(128)
        return color
    
    def facecolor(self):
        color = self.style().get(FACE_COLOR, [0, 0, 0])
        color = QColor(*color)
        #color.setAlpha(128)
        return color
        
            
    def viewScale(self):
        if self.scene() is None:
            return 1
        else:
            return self.scene().views()[0].viewScale()
        
    def style(self):
        if self.isSelected():
            return self._select_style
        elif self._highlighted:
            return self._highlight_style
        else:
            return self._style
    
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
        print('Enter')
        self.setHighLighted(True)
    
    def hoverLeaveEvent(self, event):
        self.setHighLighted(False)
    def _pen(self):
        pen = QPen()
        print(self.linecolor(), self.linewidth())
        pen.setColor(self.linecolor())
        pen.setWidthF(self.linewidth())
        return pen
           
    def _brush(self):
        return QBrush(self.facecolor())
        
    def updateStyle(self):
        pass
        
        
class GraphicsModelItem(GraphicsItem):
    def __init__(self, model=None, pixel_size_cm=None, **kwargs):                
        self.model = model
        self._pixel_size_cm = pixel_size_cm
        super().__init__(**kwargs)

        self.model.update_event.connect(self.modelUpdate)
      
    def itemChange(self, change, value):  
        super().itemChange(change, value)
        if change == self.ItemPositionHasChanged:               
            self.graphicsPositionToModel()      
        return value                                       

    def pixelSizeCM(self):
        return self._pixel_size_cm
    
    def setPixelSizeCM(self, pixel_size_cm):
        self._pixel_size_cm = pixel_size_cm
        
    def graphicsPositionToModel(self):
        pass
        
    def cm_to_pixel_point(self, value):
        return QPointF(*[vi/self.pixelSizeCM() for vi in value])
    
    def pixel_point_to_cm(self, point):
        return [point.x()*self.pixelSizeCM(), point.y()*self.pixelSizeCM()]
    
    def modelUpdate(self, event_data):
        src, label, old_value, value = event_data
        if label in [labels.POSITION, labels.VERTICES]:
            self.modelPositionToGraphics()
    
    def modelPositionToGraphics(self):
        pass
    
    
        
            
class GraphicsPoint(QGraphicsEllipseItem, GraphicsModelItem):   
    __pen = None
    __brush = None
    
    _style = {RADIUS: 10,
              FACE_COLOR: [0, 255, 0, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 1}
    
    _highlight_style = {RADIUS: 50,
                  FACE_COLOR: [0, 255, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 1}
    
    _select_style = {RADIUS: 50,
                  FACE_COLOR: [0, 255, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 1}
    
    
    
    def __init__(self, model=None, pixel_size_cm=1, **kwargs):
        
        super().__init__(model=model, pixel_size_cm=pixel_size_cm, **kwargs)
        self.updateStyle()
        self.modelPositionToGraphics()
                        
    def drawRect(self):
        return QRectF(QPointF(-self.radius(), -self.radius()),
                      QSizeF(2*self.radius(), 2*self.radius()))
        
    
    def graphicsPositionToModel(self):
        cm = self.pixel_point_to_cm(self.pos())        
        self.model.position = cm
    
    def modelPositionToGraphics(self):               
        self.setPos(self.cm_to_pixel_point(self.model.position))
                    
    def radius(self):
        radius =  self.style()[RADIUS] * self.viewScale()
        return radius
        
         
    def updateStyle(self):
        self.setPen(self._pen())
        self.setBrush(self._brush())
        self.setRect(self.drawRect())
                      

    
  
        
    
class GraphicsSourceNM(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [139, 0, 0, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 2}
    
    _highlight_style = {RADIUS: 20,
                  FACE_COLOR: [139, 0, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 2}
    
    _select_style = {RADIUS: 20,
                  FACE_COLOR: [139, 0, 0, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 2}
    

class GraphicsSourceCT(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [34, 139, 35, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 0}
    
    _highlight_style = {RADIUS: 20,
                  FACE_COLOR: [34, 139, 35, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 2}
    _select_style = {RADIUS: 20,
                     FACE_COLOR: [34, 139, 35, 128],
                     LINE_COLOR: [0, 0, 0],
                     LINE_WIDTH: 2}
    

class GraphicsSourceXray(GraphicsPoint):
    _style = {RADIUS: 10,
              FACE_COLOR: [34, 34, 139, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 1}
    
    _highlight_style = {RADIUS: 20,
                  FACE_COLOR: [34, 34, 139, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 1}
    
    _select_style = {RADIUS: 20,
                  FACE_COLOR: [34, 34, 139, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 1}
    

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
        
class Cross(QGraphicsPolygonItem, GraphicsModelItem):
    _style = {
              FACE_COLOR: [139, 34, 139, 128],
              LINE_COLOR: [0, 0, 0],
              LINE_WIDTH: 3,
              WIDTH: 10,
              HEIGHT: 10,
              THICKNESS: 0.3}
    
    _highlight_style = {
                  FACE_COLOR: [139, 34, 139, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 5,
                  WIDTH: 20,
                  HEIGHT: 20,
                  THICKNESS: 0.3}
    
    _select_style = {
                  FACE_COLOR: [139, 34, 139, 128],
                  LINE_COLOR: [0, 0, 0],
                  LINE_WIDTH: 5,
                  WIDTH: 20,
                  HEIGHT: 20,
                  THICKNESS: 0.3}
    
    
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
        
    # def points(self):
    #     T = self.thickness()
    #     return [[-1, -1],
    #             [-1+T, -1],
    #             [0, -T], #
    #             [1-T, -1], 
    #             [1, -1],
    #             [T, 0], #
    #             [1, 1],
    #             [1-T, 1], 
    #             [0, T], #
    #             [-1+T, 1],
    #             [-1, 1],
    #             [-T, 0],    #          
    #             [-1, -1]]

    def width(self):
        return self.style()[WIDTH] * self.viewScale()

    def height(self):
        return self.style()[HEIGHT] * self.viewScale()
    
    def linewidth(self):
        return self.style()[LINE_WIDTH] * self.viewScale()
    
    def linecolor(self):
        return QColor(*self.style()[LINE_COLOR])
    
    def thickness(self):
        return self.style()[THICKNESS]

    def facecolor(self):
        return QColor(*self.style()[FACE_COLOR])
    
    def _polygon(self):
        w, h = self.width(), self.height()
        
        Xp = [QPointF(xi[0]*w*0.5, xi[1]*h*0.5) for xi in self.points()]
        
        return QPolygonF(Xp)
    
    def graphicsPositionToModel(self):
        self.model.position = self.pixel_point_to_cm(self.pos())
        
    def modelPositionToGraphics(self):
        self.setPos(self.cm_to_pixel_point(self.model.position))
        
    def updateStyle(self):
        self.setPen(self._pen())
        self.setBrush(self._brush())
        self.setPolygon(self._polygon())

class Marker(QGraphicsRectItem, GraphicsItem):
    _style = {MARKER_SIZE: 10,
              LINE_WIDTH: 2}         
         
    _highlight_style = {MARKER_SIZE: 20,
                        LINE_WIDTH: 2}    
    
    _select_style = {MARKER_SIZE: 20,
                     LINE_WIDTH: 2}
    
    
    def __init__(self, parent_line=None, **kwargs):
        self.parent_line = parent_line
        super().__init__(**kwargs)
        
        
    def drawRect(self):
        marker_size = self.markerSize()
        return QRectF(QPointF(-0.5*marker_size, -0.5*marker_size),
                      QSizeF(marker_size, marker_size))
    
    def hoverEnterEvent(self, event):
        print('Enter')
        self.parent_line.setHighLighted(True)

    def hoverLeaveEvent(self, event):
        self.parent_line.setHighLighted(False)
    
    def markerSize(self):
        return self.style()[MARKER_SIZE] * self.parent_line.viewScale()
    
    def linecolor(self):
        color = self.parent_line.linecolor()
        print(self.isSelected(), self.parent_line.isHighlighted())
        if not self.isSelected() and not self.parent_line.isHighlighted():
            color.setAlpha(0)
        return color
    
    def facecolor(self):
        color = self.parent_line.facecolor()
        color.setAlpha(0)
        return color
    
    def updateStyle(self):
        self.setRect(self.drawRect())
        self.setPen(self._pen())
        self.setBrush(self._brush())
        
    def itemChange(self, change, value):
        super().itemChange(change, value)
        if change == self.ItemPositionHasChanged:               
            self.parent_line.graphicsPositionToModel(self)  
        if change == self.ItemSelectedHasChanged:
            self.parent_line.setHighLighted(self.isSelected())
        
        return value
    
    def _pen(self):
        pen = super()._pen()
        pen.setStyle(Qt.DotLine)
        return pen
   
class GraphicsLine(QGraphicsLineItem, GraphicsModelItem):

    
    _style = {LINE_WIDTH: 0,
              LINE_COLOR:  [0, 255, 0]}
    
    _highlight_style = {LINE_COLOR:  [0, 255, 0],                        
                        LINE_WIDTH: 0}
    
    
    _select_style = {LINE_COLOR:  [0, 255, 0],                     
                     LINE_WIDTH: 0}
    
    _pixel_size_cm = 1
    marker1 = None
    marker2 = None
    
    _selectable = False
    _movable = False
    
    def __init__(self, model=None,  pixel_size_cm=1, **kwargs):   
        super().__init__(model=model, pixel_size_cm=pixel_size_cm, **kwargs)
        
        self.marker1 = Marker(parent_line=self)
        self.marker2 = Marker(parent_line=self)
        self.modelPositionToGraphics()
        #self.updateStyle()
    
    def setVisible(self, visible):
        super().setVisible(visible) 
        self.marker1.setVisible(visible)
        self.marker2.setVisible(visible)
    
    def setHighLighted(self, highlighted):
        super().setHighLighted(highlighted)
        self.marker1.setHighLighted(highlighted)
        self.marker2.setHighLighted(highlighted)
        
    def graphicsPositionToModel(self, marker=None):        
        if marker is None or marker == self.marker1:
            cm = self.pixel_point_to_cm(self.marker1.pos())
            self.model.set_vertex(0, cm)
        elif marker is None or marker == self.marker2:
            cm = self.pixel_point_to_cm(self.marker2.pos())
            self.model.set_vertex(1, cm)
    

       
    def modelPositionToGraphics(self):  
         #self.setPen(self._pen())
         self.setLine(self._line())
         if self.marker1 is not None:
             self.marker1.setPos(self._line().p1())
         if self.marker2 is not None:
            self.marker2.setPos(self._line().p2())
   
    
    
    def updateStyle(self):
        self.setPen(self._pen())
        for marker in self.marker1, self.marker2:   
            if marker is not None:               
                marker.updateStyle()
    

    def _line(self):      
        p1 = self.cm_to_pixel_point(self.model.vertices[0])
        p2 = self.cm_to_pixel_point(self.model.vertices[1])
        return QLineF(p1, p2)
    
        
class WallLine(GraphicsLine):    
    def __init__(self, model=None, pixel_size_cm=1):
        super().__init__(model=model, pixel_size_cm=pixel_size_cm)
        
        
        self.shieldings().styleChanged.connect(self.updateStyle)
        self.model.parent().shieldingChanged.connect(self.updateStyle)
        
    def linecolor(self):
        color = self.shielding().color
        if isinstance(color, str):
            color = QColor(self.shielding().color)
        elif isinstance(color, (tuple, list)):
            color =  QColor(*self.shielding().color)
        if not self.isHighlighted() or self.isSelected():
            color.setAlpha(128)
        else:
            color.setAlpha(255)
        return color
    
   
    def linewidth(self):
        return self.shielding().linewidth * self.viewScale()
        
    def shieldings(self):             
        return self.model.parent().parent().shieldings
    
    def shielding(self):       
        for item in self.shieldings().items:                      
            if item.name == self.model.shielding:
                return item
        return self.shieldings()[0]
    
   
            
    
          
  
        
        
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
    
    def view_to_model(self, marker):
     
        cm = [marker.pos().x(), marker.pos().y()]
        if marker == self.marker1:
            self.model.set_vertex_pixels(0, cm)
        elif marker == self.marker2:
            self.model.set_vertex_pixels(1, cm)
            
        self.updateLine()
    

        
    # def _line(self):
    #      p1 = QPointF(*self.model.vertices_pixels[0])
    #      p2 = QPointF(*self.model.vertices_pixels[1])
    #      return QLineF(p1, p2)


    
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
    
    
if __name__ == '__main__':
    from pyrateshield.model import Model
    from PyQt5.QtWidgets import QApplication, QMainWindow
    app = QApplication([])
    
    
    project = '../../example_projects/SmallProject/project.zip'

    model = Model.load_from_project_file(project)
    
    items = []
    for source in model.sources_nm:
        items += [GraphicsSourceNM(model=source)]
        
    for wall in model.walls:
        items += [WallLine(model=wall)]
    window = QMainWindow()
    from pyrateshield.gui.graphics import Graphics
    view = Graphics(parent=window, model=Model())
    view.scene().addItem(items[-1].marker1)
    print(view.scene().items())