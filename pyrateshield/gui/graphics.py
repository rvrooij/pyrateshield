from PyQt5.QtWidgets import  (QGraphicsPixmapItem, QApplication,  
                              QMainWindow, QGraphicsScene, QGraphicsView)

from PyQt5.QtGui import QPixmap, QPainter
from PyQt5.QtCore import Qt,  QRectF, QPoint, pyqtSignal

from functools import partial



from pyrateshield.model import Model






from pyrateshield import labels


 
from pyrateshield.model_items import (Wall, SourceNM, SourceCT, 
                                      SourceXray, CriticalPoint)

from pyrateshield.gui.graphics_items import (PixelItem, 
                                             GraphicsPoint, 
                                             GraphicsSourceNM, 
                                             GraphicsSourceCT, 
                                             GraphicsSourceXray, 
                                             GraphicsCriticalPoint, 
                                             PixelSizeLine, 
                                             WallLine, 
                                             GraphicsContourItem,
                                             FloorplanPixmap,
                                             Marker,
                                             GraphicsLine)

        


class GraphicsScene(QGraphicsScene):
    _pixel_size_line = None
    _floorplan = None
    _dosemap = None
    
    def __init__(self):
        super().__init__()
        self._floorplan = FloorplanPixmap()
        self.addItem(self._floorplan)
        self._floorplan.setZValue(-2)   
        
    def _select_all(self, select=True):
       for item in self.pixelItems():
           item.setSelected(select)
           
    def deselectAll(self):
        self._select_all(False)
   
    def selectAll(self):
        self._select_all(True)
        
    def silentSelectPixelItem(self, pixel_item, deselect_others=True):
        self.blockSignals(True)
        if deselect_others:
            for item in self.pixelItems():
                if item is pixel_item:
                    item.setSelected(True)
                else:
                    item.setSelected(False)
        else:
            
            pixel_item.setSelected(True)
        if pixel_item is not None:
            pixel_item.updateStyle()
        self.blockSignals(False)
        
    def addItem(self, item):
        if isinstance(item, GraphicsLine):
            super().addItem(item.marker1)
            super().addItem(item.marker2)
        super().addItem(item)
        
    def removeItem(self, item):
        if isinstance(item, GraphicsLine):
            super().removeItem(item.marker1)
            super().removeItem(item.marker2)
        elif isinstance(item, Marker):
            self.removeItem(item.parent_line)           
        
        super().removeItem(item)
    
    def floorplan(self):
        return self._floorplan
    
    def addDosemap(self, pixmap):     
        self.removeDosemap()
        self._dosemap = QGraphicsPixmapItem(pixmap)
        self._dosemap.setZValue(-1)          
        self.addItem(self._dosemap)
        
    def removeFloorplan(self):
        if self._floorplan is not None:
            if self._floorplan in self.items():
                self.removeItem(self._floorplan)
                
    def removeDosemap(self):
        if self._dosemap is not None:
            if self._dosemap in self.items():
                self.removeItem(self._dosemap)
    
    def removeContours(self):
        for item in self.contourItems():
            self.removeItem(item)
                
    def contourItems(self):
        return [item for item in self.items() if isinstance(item, GraphicsContourItem)]                
    def pixelItems(self):
        return [item for item in self.items() if isinstance(item, PixelItem)]
                
    def setVisiblePixelItems(self, visible):
        for item in self.pixelItems():            
                item.setVisible(visible)
            
    def removePixelSizeLine(self):
        if self._pixel_size_line is not None:
            self.scene().removeItem(self._pixel_size_line) 
            
    def pixelSizeLine(self):
        if self._pixel_size_line is None:                      
            self._pixel_size_line = PixelSizeLine()
            self.addItem(self._pixel_size_line)    
        return self._pixel_size_line
    
    def clear(self):
        for item in self.pixelItems():
            self.removeItem(item)
            
    def itemsInRect(self, rect):
        return [item for item in self.pixelItems()\
                if self.itemInRect(rect, item)]
            
    def itemInRect(self, rect, item):
        pos = item.pos()
        
        return pos.x() >= rect.left() and pos.x() <= rect.right()\
                and pos.y() <= rect.bottom() and pos.y() >= rect.top()
                
    def selectedPixelItems(self):        
        selected_pixel_items = set()
        for item in self.selectedItems():
            if isinstance(item, Marker):
                item = item.parent_line
            selected_pixel_items.add(item)
        return list(selected_pixel_items)
        
                
    def updateStyles(self):
        for item in self.pixelItems() + self.contourItems():
            item.updateStyle()

class Graphics(QGraphicsView):
    
    _zoomRect = None
    mouseButtonDown = False
    leftMouseClick = pyqtSignal(object, object)
    rightMouseClick = pyqtSignal(object, object)
    mouseMove = pyqtSignal(object)
    mouseRelease = pyqtSignal(object)
    
    model = None

    pixel_item_class_map = {SourceNM:       GraphicsSourceNM,
                            SourceXray:     GraphicsSourceXray,
                            SourceCT:       GraphicsSourceCT,
                            CriticalPoint:  GraphicsCriticalPoint,
                            Wall:           WallLine}
    
        
    def __init__(self, model=None, scene=None, parent=None):
        if model is None:
            model = Model()
        
        if scene is None:
            scene = GraphicsScene()
            
        super().__init__(scene, parent=parent)
   
        self.setRenderHints(QPainter.HighQualityAntialiasing)
        self.setModel(model)
        self.viewScale()
        
    
    def selectedModelItems(self):
        items = self.scene().selectedItems()
        
        points = [item.model for item in items\
                  if not isinstance(item, Marker)]
            
        lines = []
        for item in items:
            if isinstance(item, Marker):
                if item.parent_line not in lines:
                    lines += [item.parent_line.model]
                        
        return self.model.sort_model_items(points + lines)
    
 
    def mouseMoveEvent(self, event):
        self.mouseMove.emit(event)
        super().mouseMoveEvent(event)
        
    def mouseReleaseEvent(self, event):
        self.mouseButtonDown = False
        self.mouseRelease.emit(event)
        super().mouseReleaseEvent(event)
        
    def mousePressEvent(self, event):
        item = self.itemAt(event.pos())
        
        if event.button() == 1:  # Left mouse button
            self.leftMouseClick.emit(event, item)
            self.mouseButtonDown = True
     
        elif event.button() == 2:  # Right mouse button
            self.rightMouseClick.emit(event, item)
            self.mouseButtonDown = True
            
        super().mousePressEvent(event)
        
        
    def disconnect_model(self):       
        self._pixel_size_line = None
    
    def setModel(self, model):
                    
        self.model = model
        
        self.scene().floorplan()

        for sequence in (self.model.sources_nm,
                         self.model.sources_ct,
                         self.model.sources_xray,
                         self.model.critical_points,
                         self.model.walls):
            
            cbk = partial(self.model_item_about_to_be_removed, sequence)
            sequence.rowsAboutToBeRemoved.connect(cbk)
            
            cbk = partial(self.model_item_inserted, sequence)
            sequence.rowsInserted.connect(cbk)
        self.scene().floorplan().setArray(self.model.floorplan.image)
        
        
        self.model.floorplan.update_event.connect(self.update_floorplan)
        self.refresh()
    
    def update_floorplan(self, event_data):
        src, label, old_value, value = event_data
        if label == labels.IMAGE:
            self.scene().floorplan().setArray(self.model.floorplan.image)
            self.refresh()
        elif label == labels.GEOMETRY:
            self.refresh()
            
    
    def refresh(self):
        self.resetZoom()
        self.scene().clear()

        self.create_pixel_items()
        self.fit_view()
        
        
    def model_item_inserted(self, sequence, index):
        model_item = sequence.itemAtIndex(index)
        self.create_pixel_item(model_item, select=True)

    def model_item_about_to_be_removed(self, sequence, index):
        # remove graphics item
        model_item = sequence.itemAtIndex(index)
        
        pixel_item = self.pixel_item_for_model_item(model_item)
       
        if pixel_item is not None:            
            self.scene().removeItem(pixel_item)        
            del pixel_item
            

        
    def floorplan_update(self, event_data):
        if event_data[1] == labels.GEOMETRY:
            pixel_size_cm = self.model.floorplan.geometry.pixel_size_cm
            for item in self.scene().pixelItems():
                if item is not self.pixelSizeLine():
                    item.setPixelSizeCM(pixel_size_cm)
                    
        elif event_data[1] == labels.IMAGE:
            self.load_floorplan()

    
    def pixel_item_for_model_item(self, model_item):
        if isinstance(model_item, PixelItem):
            return model_item
        
        for pixel_item in self.scene().pixelItems():                
            if isinstance(pixel_item, WallLine):
                if pixel_item.model is model_item:
                    return pixel_item
            elif isinstance(pixel_item, GraphicsPoint):             
                if pixel_item.model is model_item:
                    return pixel_item


    def create_pixel_items(self):
        for model_item in [*self.model.sources_nm,
                           *self.model.sources_ct,
                           *self.model.sources_xray,
                           *self.model.walls,
                           *self.model.critical_points]:
            self.create_pixel_item(model_item, select=False)
        
    def create_pixel_item(self, model_item, select=True):

        pixel_item_class  = self.pixel_item_class_map[model_item.__class__]
        pixel_size_cm = self.model.floorplan.geometry.pixel_size_cm
        
        pixel_item = pixel_item_class(model_item, pixel_size_cm=pixel_size_cm)
                                    
        
        self.last_item_added = pixel_item
        
        self.scene().addItem(pixel_item)
        return pixel_item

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

    def fit_view(self):        
        self.fitInView(self.zoomRect(), Qt.KeepAspectRatio)
        self.scene().updateStyles()
        
    def viewScale(self):
        delta = self.mapToScene(QPoint(1,1)) - self.mapToScene(QPoint(0,0))
        return delta.x()
        
    def resizeEvent(self, *args):
        super().resizeEvent(*args)
        self.fit_view()
        

    
    # def pixelItemAt(self, pos):
    #     item = self.itemAt(pos)
        
    #     if isinstance(item, Marker):            
    #         item = item.parentItem()               
    #     elif not isinstance(item, PixelObject):
    #         item = None
    #     return item
        
    # def markerAt(self, pos):
    #     item = super().itemAt(pos)
    #     if isinstance(item, Marker):
    #         return item
        
        
       
      
        

    


        
        

if __name__ == '__main__':
    
    app = QApplication([])
    
    
    project = '../../example_projects/SmallProject/project.zip'

    model = Model.load_from_project_file(project)
    window = QMainWindow()
    
    view = Graphics(parent=window, model=model)
    
   
    window.setCentralWidget(view)
    
    
   
    
    
    

    
    window.show()
    

  

    app.exec_()
