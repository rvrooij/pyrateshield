from PyQt5.QtWidgets import  (QGraphicsPixmapItem, QApplication,  
                              QMainWindow, QGraphicsScene, QGraphicsView)

from PyQt5.QtGui import QPainter, QTransform
from PyQt5.QtCore import Qt, pyqtSignal, QRectF

from functools import partial



from pyrateshield.model import Model
from pyrateshield.gui.legend import Legend





from pyrateshield import labels


 
from pyrateshield.model_items import (Wall, SourceNM, SourceCT, 
                                      SourceXray, CriticalPoint)

from pyrateshield.gui.graphics_items import (GraphicsModelItem, 
                                             
                                             GraphicsSourceNM, 
                                             GraphicsSourceCT, 
                                             GraphicsSourceXray, 
                                            
                                             PixelSizeLine, 
                                             GraphicsWall, 
                                             GraphicsContourItem,
                                             FloorplanPixmap,
                                             Marker,
                                             Cross)
                                            

        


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
       self.blockSignals(True)
       for item in self.graphicsModelItems() + self.markers():
           item.setSelected(select)
       self.blockSignals(False)
       self.selectionChanged.emit()
       
    def deselectAll(self):       
        self._select_all(False)
   
    def selectAll(self):
        self._select_all(True)
        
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
        return [item for item in self.items()\
                if isinstance(item, GraphicsContourItem)]    
            
    def graphicsModelItems(self):
        return [item for item in self.items()\
                if isinstance(item, GraphicsModelItem)]
            
    def walls(self):
        return [item for item in self.items()\
                if isinstance(item, GraphicsWall)]
            
    def markers(self):
        return [item for item in self.items()\
                if isinstance(item, Marker)]
                
    def setVisibleGraphicsModelItems(self, visible):
        for item in self.graphicsModelItems():            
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
        for item in self.graphicsModelItems():
            self.removeItem(item)
        self.removeDosemap()
        self.removeContours()
            
    def itemsInRect(self, rect):
        return [item for item in self.graphicsModelItems() + self.markers()\
                if self.itemInRect(rect, item)]
            
    def itemInRect(self, rect, item):
        pos = item.pos()
        
        return pos.x() >= rect.left() and pos.x() <= rect.right()\
                and pos.y() <= rect.bottom() and pos.y() >= rect.top()
                
    def selectedGraphicsModelItems(self):        
        return [item for item in self.items()\
                if isinstance(item, GraphicsModelItem)]

                
    def updateStyles(self):
        for item in self.graphicsModelItems() + self.contourItems():
            item.updateStyle()
            
            
    def sceneUnitsToPoints(self, scene_units):
        dpi = QApplication.desktop().physicalDpiX()
        
        scale_factor = self.width() / self.sceneRect().width()
            
        pixels = scene_units * scale_factor
        
        points = pixels * 72 / dpi
        return points
    
    def pointsToSceneUnits(self, points):
        dpi = QApplication.desktop().physicalDpiX()
        
        # Convert points to pixels
        pixels = points * dpi / 72.0
    
       
        scale_factor = self.width() / self.sceneRect().width()
        
        
    
        # Convert pixels to scene units
        scene_units = pixels / scale_factor
        return scene_units

class Graphics(QGraphicsView):
    _legend = None
    _show_legend = False
    
    _zoomRect = None

    leftMouseClick      = pyqtSignal(object, object)
    rightMouseClick     = pyqtSignal(object, object)
    mouseMove           = pyqtSignal(object)
    mouseRelease        = pyqtSignal(object)
    

    pixel_item_class_map = {SourceNM:       GraphicsSourceNM,
                            SourceXray:     GraphicsSourceXray,
                            SourceCT:       GraphicsSourceCT,
                            CriticalPoint:  Cross,
                            Wall:           GraphicsWall}
    
        
    def __init__(self, model=None, scene=None, parent=None):
        if model is None:
            model = Model()
        
        if scene is None:
            scene = GraphicsScene()
            
        
        super().__init__(scene, parent=parent)
   
        self.setRenderHints(QPainter.HighQualityAntialiasing)
        self.setModel(model)
        
       
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
      
    
    def legend(self):
        if self._legend is None:
            self._legend = Legend(model=self.model.dosemap_style)
        return self._legend
    
    def showLegend(self):
        self._show_legend = True
        self.scene().update()
        self.update()
        
    def hideLegend(self):
        self._show_legend = False
        self.scene().update()
        self.update()
        
    def visibleRect(self):
        return self.mapToScene(self.viewport().rect()).boundingRect()
    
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
    
    def wheelEvent(self, event):
        zoom_in_factor = 1.05
        zoom_out_factor = 0.95
        zoom_steps = 10

        angle = event.angleDelta().y() / 8
        steps = angle / 15

        if steps > 0:
            for _ in range(zoom_steps):
                zoom_factor = self.zoomFactor() * zoom_in_factor
        else:
            for _ in range(zoom_steps):
                zoom_factor = self.zoomFactor() * zoom_out_factor
        
        zoom_factor = max(0.1, min(zoom_factor, 50.0))
        
        self.setTransform(QTransform().scale(zoom_factor, zoom_factor))

        if steps < 0 and  self.visibleRect().contains(self.sceneRect()):
            self.fitInView(self.sceneRect(), Qt.KeepAspectRatio)
        
        self.zoomChanged()
        
         
    def mouseMoveEvent(self, event):
        self.mouseMove.emit(event)
        super().mouseMoveEvent(event)
        
    def mouseReleaseEvent(self, event):       
        self.mouseRelease.emit(event)
        super().mouseReleaseEvent(event)
    
    def selectionToModel(self):        
        for item in self.scene().selectedGraphicsModelItems():  
               item.graphicsPositionToModel(override_block=True)
        
    
    def mousePressEvent(self, event):
        
        item = self.itemAt(event.pos())

        
        
        if event.button() == 1:  # Left mouse button
            self.leftMouseClick.emit(event, item)
          
     
        elif event.button() == 2:  # Right mouse button
            self.rightMouseClick.emit(event, item)
           
            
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
        self._legend = None
        self._show_legend = False
        self.create_pixel_items()
        self.scene().updateStyles()
        
        
        
    def model_item_inserted(self, sequence, index):
        model_item = sequence.itemAtIndex(index)
        self.create_pixel_item(model_item, select=True)

    def model_item_about_to_be_removed(self, sequence, index):

        model_item = sequence.itemAtIndex(index)
        
        pixel_item = self.pixel_item_for_model_item(model_item)
       
        if pixel_item is not None:            
            self.scene().removeItem(pixel_item)        
            del pixel_item
            

        
    def floorplan_update(self, event_data):
        if event_data[1] == labels.GEOMETRY:
            pixel_size_cm = self.model.floorplan.geometry.pixel_size_cm
            for item in self.scene().graphicsModelItems():
                if item is not self.pixelSizeLine():
                    item.setPixelSizeCM(pixel_size_cm)
                    
        elif event_data[1] == labels.IMAGE:
            self.load_floorplan()

    
    def pixel_item_for_model_item(self, model_item):
        if isinstance(model_item, GraphicsModelItem):
            return model_item
        
        for pixel_item in self.scene().graphicsModelItems():                                       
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
        
        pixel_item = pixel_item_class(model=model_item, pixel_size_cm=pixel_size_cm)
         
        self.scene().addItem(pixel_item)

        return pixel_item

  
    def zoomFactor(self):
        return self.transform().m11()
   
    def zoomChanged(self):
        for wall in self.scene().walls():
            wall.updateLineStyle()
        for contour in self.scene().contourItems():
            contour.updateStyle()
 
    
    def setZoomRect(self, rect):       
        self.fitInView(rect, Qt.KeepAspectRatio)
        self.zoomChanged()
        
    def resetZoom(self):
        self.setZoomRect(self.sceneRect())

    def resizeEvent(self, *args):
        super().resizeEvent(*args)
        if self.visibleRect().contains(self.sceneRect()):
            self.resetZoom()
  
    def paintEvent(self, event):
        # Call the base class paintEvent to ensure proper drawing
        super().paintEvent(event)
        if self._show_legend:
            self.paintLegend()
            
    def paintLegend(self):
        p = QPainter(self.viewport())
        p.setRenderHints(self.renderHints())
        rect = QRectF(self.legend().left(), self.legend().top(),
                      self.legend().sceneRect().width(),
                      self.legend().sceneRect().height())
        
        self.legend().render(p, rect)#QRectF(self.viewport().rect()))


        
        

if __name__ == '__main__':
    
    app = QApplication([])
    
    
    project = '../../example_projects/SmallProject/project.zip'

    model = Model.load_from_project_file(project)
    window = QMainWindow()
    
    view = Graphics(parent=window, model=model)
    window.resize(1920, 1080)
    
   
    window.setCentralWidget(view)
    
    # view.legend.setBottomRight()
   
    
   
    

    
    window.show()
    
    
  

    app.exec_()
