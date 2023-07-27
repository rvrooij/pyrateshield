# -*- coding: utf-8 -*-
from PyQt5.QtWidgets import  (QGraphicsPixmapItem,   QWidget, QApplication,  
                              QMainWindow, QGraphicsScene, QGraphicsView)
from PyQt5.QtCore import Qt, QPointF,  pyqtSignal
from PyQt5.QtGui import QMouseEvent
from pyrateshield import labels

from pyrateshield.modelitem import ModelItem
#from pyrateshield.gui.graphics_items import PixelObject, Marker,ZoomRect, WallLine, GraphicsPoint, PixelSizeLine


class Mouse(QWidget):  
    itemSelected    = pyqtSignal(object)
    mousePressed    = pyqtSignal(QPointF)
    mouseReleased   = pyqtSignal(QPointF)
    newPixelItem    = pyqtSignal(QPointF, str)
    rightClicked    = pyqtSignal(QPointF, object, object)
    dragEvent       = pyqtSignal(QPointF)
    panEvent        = pyqtSignal(QPointF)
    
    _point_setter   = None
    _selected_item  = None
    
    def __init__(self, graphics=None, toolbar=None):
        super().__init__()
        self.graphics = graphics
        self.toolbar = toolbar
        # Connect the mouse press and mouse move events to the relevant methods
        self.graphics.mousePressEvent   = self.mousePressEvent
        # self.graphics.mouseMoveEvent    = self.mouseMoveEvent
        # self.graphics.mouseReleaseEvent = self.mouseReleaseEvent

    
            
    def startZoom(self, point):
        self._zoomrect = ZoomRect(point)
        self._point_setter = self._zoomrect.set_point
        self.graphics.scene().addItem(self._zoomrect)
    
    
    
    
    def mousePressEvent(self, event: QMouseEvent):
        # Get the position of the mouse click
        
        item = self.graphics.pixelItemAt(event.pos())
        marker = self.graphics.markerAt(event.pos())

        # Convert the position to scene coordinates
        self.mouse_press_point = self.graphics.mapToScene(event.pos())
       
        #self.mouseDownEvent.emit(self.mouse_press_point)
        
        tool = self.toolbar.selected_tool()
        
     
        if event.button() == Qt.RightButton:
            self.rightClicked.emit(self.mouse_press_point, item, marker)
        elif event.button() != Qt.LeftButton:
            return        
        elif tool is None and item is not None and item.isSelected():
            self.startMoveItem(item, marker=marker)
        elif tool is None and item is not None:
            self.graphics.scene().selectPixelItem(item)
        elif tool == self.toolbar.ZOOM:
            self.startZoom(self.mouse_press_point)
        elif tool in (labels.SOURCES_NM, 
                      labels.SOURCES_CT, 
                      labels.SOURCES_XRAY,
                      labels.CRITICAL_POINTS, 
                      labels.WALLS):
            
            self.newPixelItem.emit(self.mouse_press_point, tool)
            
        elif tool == self.toolbar.MOVE:
            self.startDrag()
            self._point_setter = self.drag
        elif tool == self.toolbar.PAN:
            self.startDrag()
            self._point_setter = self.pan
        self.mousePressed.emit(self.mouse_press_point)
        
    def startDrag(self):
        self.graphics.setCursor(Qt.ClosedHandCursor)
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
            self.graphics.scene().removeItem(self._zoomrect)                
            self.graphics.setZoomRect(self._zoomrect.rect)
            
        
    def mouseReleaseEvent(self, event: QMouseEvent):
        self.graphics.setCursor(Qt.ArrowCursor)
        # Get the position of the mouse
        mouse_pos = event.pos()
      
        # Convert the position to scene coordinates
        scene_pos = self.graphics.mapToScene(mouse_pos)
        
        #self.mouseReleaseEvent.emit(scene_pos)
        
        tool = self.toolbar.selected_tool()
     
        if self._point_setter:
            
            self.mouseMoveEvent(event)
   
            self._point_setter = None
            
            if tool == self.toolbar.ZOOM:
                self.finishZoom()
                
        self.mouseReleased.emit(scene_pos)
        

    def mouseMoveEvent(self, event: QMouseEvent):
     
        # Get the position of the mouse
        mouse_pos = event.pos()
      
        # Convert the position to scene coordinates
        scene_pos = self.graphics.mapToScene(mouse_pos)
    
        #self.mouseMoveEvent.emit(scene_pos)
        
        if self._point_setter:
            self._point_setter(scene_pos)
            self.graphics.scene().update()
            
        else:
            tool = self.toolbar.selected_tool()
            
            if tool is None:
                # Find the item that the mouse is currently hovering over
                item = self.graphics.pixelItemAt(mouse_pos)
                
                self.mouseOverItem(item)