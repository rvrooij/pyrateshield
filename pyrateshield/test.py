from PyQt5.QtWidgets import QPushButton, QWidget, QHBoxLayout, QApplication, QGraphicsPolygonItem, QMainWindow, QGraphicsScene, QGraphicsView, QGraphicsLineItem
from PyQt5.QtGui import QPen, QPainter, QMouseEvent, QTransform, QPolygonF, QBrush, QColor, QPixmap, QImage
from PyQt5.QtCore import Qt, QPointF, QPoint
import imageio
import numpy as np
import math
from pyrateshield.model import Model
from pyrateshield.dosemapper import Dosemapper
import matplotlib.pyplot as plt

from scipy.ndimage import zoom

from matplotlib.cm import get_cmap
from matplotlib.colors import LogNorm
import copy

def prepare_np_array(np_array):
    if np_array is None:
        np_array = np.random.rand(100, 100)*255
    if np_array.ndim == 2:
        np_array = np_array/np.max(np_array) * 255
        
        np_array = np.stack([np_array]*3, axis=2)
        
    if np_array.ndim == 3 and np_array.shape[2] == 4:
        np_array = np_array[..., :3]
    elif np_array.ndim == 3 and np_array.shape[2] in (3, 4):
        np_array = np_array[..., :3]
        
    np_array = np_array.astype('uint8')

    return np_array

def resize_array(source_array, target_shape):
    zoom_factors = [float(t) / s for s, t in zip(source_array.shape, target_shape)]
    resized_array = zoom(source_array, zoom_factors, order=1)
    return resized_array

def numpy_array_to_qimage(numpy_array):
    height, width, channel = numpy_array.shape
    bytes_per_line = channel * width
    qimage = QImage(numpy_array.data, width, height, bytes_per_line, QImage.Format_RGB888)
    return qimage


class FloorplanController(QWidget):
    def __init__(self, model=None, view=None):
        self.model = model
        self.view = view
        self.pixel_size_cm = self.model.floorplan.geometry.pixel_size_cm
        self.layout = QHBoxLayout(self)
        
    
    

class FloorplanView(QWidget):
    _point_setter = None
    _pixmap_overlay = None
    _np_floorplan = None
    _np_dosemap = None
    def __init__(self):
        super().__init__()
        self.create_widgets()
        self.create_layout()
        self.set_widgets()
        self.set_callbacks()
        self.set_floorplan()
        #self.set_dosemap()
        
    def create_widgets(self):
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.button = QPushButton('test')
        
    def create_layout(self):
        self.layout = QHBoxLayout(self)
        self.layout.addWidget(self.view)
        self.layout.addWidget(self.button)
        
    def resizeEvent(self, *args):
        super().resizeEvent(*args)
        self.view.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)
        
    def set_widgets(self):
        self.view.setRenderHint(QPainter.HighQualityAntialiasing)
        
    def set_callbacks(self):
        self.button.clicked.connect(self.button_cbk)
        
    def button_cbk(self):
        pass
        
    def clear(self):
        self.scene.clear()
        
    def set_floorplan(self, np_floorplan=None):
        self.clear()
        
        np_floorplan = self._np_floorplan if np_floorplan is None else np_floorplan
        
        self._np_floorplan = prepare_np_array(np_floorplan)
        
        print(self._np_floorplan.shape)
        
        q_floorplan = numpy_array_to_qimage(self._np_floorplan)
        
        self.pixmap_overlay = QPixmap(q_floorplan.size())
        painter = QPainter(self.pixmap_overlay)
        print(q_floorplan.size())
        painter.drawImage(QPoint(0, 0), q_floorplan)
        
        self.scene.addPixmap(self.pixmap_overlay)
        
        
    def get_cmap(self):
        cmap = copy.copy(get_cmap('jet'))
        
        alphas = np.linspace(0, 1, cmap.N)
        cmap._init()
        cmap._lut[:len(alphas), -1] = alphas            
        cmap.set_under(alpha=0)
        return cmap
        
        
    def set_dosemap(self, np_dosemap=None):
        if self.pixmap_overlay is None:
            raise RuntimeError
        
        
            

        np_dosemap = self._np_dosemap if np_dosemap is None else np_dosemap
        np_dosemap = np.log(np_dosemap)
        
        np_dosemap = resize_array(np_dosemap, self._np_floorplan.shape)
        np_dosemap = np.log10(np_dosemap)
        cmap = self.get_cmap()
        colored_image = cmap(np_dosemap) * 255
        
        print(colored_image.shape)
        self._np_dosemap = colored_image
        print(self._np_dosemap.shape)

        q_dosemap = numpy_array_to_qimage(self._np_dosemap)
        
        
        
        print(q_dosemap.size())
        
        #self.scene.addPixmap(QPixmap.fromImage(q_dosemap))
        print('paint')
        painter = QPainter(self.pixmap_overlay)
        painter.setOpacity(0.5)
        painter.drawImage(QPoint(0,0), q_dosemap)
        painter.end()
        self.scene.addPixmap(self.pixmap_overlay)
        #self.view.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)
        
        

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



class LineDrawingWidget(QWidget):
    _point_setter = None
    def __init__(self, pixel_size_cm=1, walls=[]):
        super().__init__()
        self.walls = walls
        self.layout = QHBoxLayout(self)
        
        self.pixel_size_cm = pixel_size_cm

        # Create the scene to hold the line drawing
        self.scene = QGraphicsScene()
        
        
        self.pixmap_floorplan = QImage('floorplan.png')
        self.image_item = self.scene.addPixmap(QPixmap.fromImage(self.pixmap_floorplan))
        
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.HighQualityAntialiasing)
        #self.setCentralWidget(self.view)
        self.layout.addWidget(self.view)
        self.button = QPushButton('test')
        self.button.clicked.connect(self.button_cbk)
        self.layout.addWidget(self.button)
        self.setLayout(self.layout)

        # Connect the mouse press and mouse move events to the relevant methods
        self.view.mousePressEvent = self.mousePressEvent
        self.view.mouseMoveEvent = self.mouseMoveEvent
        self.view.mouseReleaseEvent = self.mouseReleaseEvent

        # Keep track of whether the first point has been selected yet
        self.first_point_selected = False

        # Store the last line that the mouse hovered over
        self.last_hovered_line = None
        self.lines = []
        self.view.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)
        
    def button_cbk(self, _=None):
        self.show_dosemap()
        
    def show_dosemap(self):
        self.clear()
        self.overlay_pixmap = QPixmap(self.pixmap_floorplan.size())
        
        dosemap = imageio.v3.imread('dosemap.png')
        dosemap = dosemap[:, :, :3]
       
        
        target_shape = [self.pixmap_floorplan.size().height(), self.pixmap_floorplan.size().width(), dosemap.shape[2]]
        dosemap = resize_array(dosemap, target_shape)
        
       
        
        self.pixmap_dosemap = numpy_array_to_qimage(dosemap.astype('uint8'))
        
        painter = QPainter(self.overlay_pixmap)
        painter.drawImage(QPoint(0,0), self.pixmap_floorplan)
        painter.setOpacity(0.7)
        painter.drawImage(QPoint(0,0), self.pixmap_dosemap)
        painter.end()
        self.scene.addPixmap(self.overlay_pixmap)
        self.scene.update()        
        
        
    def clear(self):
        self.scene.clear()
        self.lines = []
    
    def reset(self):
        self.clear()
        self.draw()
        
    def draw(self):
        self.scene.addPixmap(self.pixmap_floorplan)
        for wall in self.walls:
            self.plot_wall(wall)
        
        
    def plot_wall(self, wall, legacy=True):
        p1 = QPointF(*self.cm_to_pixels(wall.vertices[0]))
        p2 =  QPointF(*self.cm_to_pixels(wall.vertices[1]))
        if legacy:
            height = self.pixmap_floorplan.size().height()
            p1.setY(height - p1.y())
            p2.setY(height - p2.y())
            
        
        line = HoverableLine(p1.x(), p1.y(), p2.x(), p2.y())
        self.lines.append(line)
        self.scene.addItem(line)
        
    def cm_to_pixels(self, cm):
        return [cm[0]/self.pixel_size_cm, cm[1]/self.pixel_size_cm]
        
    def resizeEvent(self, *args):
        super().resizeEvent(*args)
        self.view.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)

    def mousePressEvent(self, event: QMouseEvent):
        # Get the position of the mouse click
        click_pos = event.pos()
        item = self.view.itemAt(click_pos)
    
        # Convert the position to scene coordinates
        scene_pos = self.view.mapToScene(click_pos)
   
        if item is self.image_item:
            line = HoverableLine(scene_pos.x(), scene_pos.y(),
                                 scene_pos.x(), scene_pos.y())
            self.scene.addItem(line)
            self.lines.append(line)
            self._point_setter = line.setP2
        elif isinstance(item, QGraphicsPolygonItem):
         
            for line in self.lines:
                if line.containsItem(item):
                    if item == line.marker1:
                        self._point_setter = line.setP1
                    elif item == line.marker2:
                        self._point_setter = line.setP2
            
                
                
                # if not self.first_point_selected:
                #     # This is the first click, so store the point as the start of the line
                #     self.start_point = scene_pos
                    
                
    def mouseReleaseEvent(self, event: QMouseEvent):
     
        if self._point_setter:
            self.mouseMoveEvent(event)

            self._point_setter = None
            
            
        
        # if self.start_point:
        #     scene_pos = self.view.mapToScene(event.pos())
        #     # This is the second click, so draw the line
        #     line = HoverableLine(self.start_point.x(), 
        #                          self.start_point.y(), scene_pos.x(), scene_pos.y(), 
        #                          self.pen, self.scene)
        #     self.lines.append(line)
        #     self.start_point = None
            
    
        
    def mouseMoveEvent(self, event: QMouseEvent):
   
        # Get the position of the mouse
        mouse_pos = event.pos()
    
        # Convert the position to scene coordinates
        scene_pos = self.view.mapToScene(mouse_pos)
    
        
        if self._point_setter:
            self._point_setter(scene_pos)
            
        else:
            # Find the item that the mouse is currently hovering over
            item = self.view.itemAt(mouse_pos)
        
            
                
            for line in self.lines:
                if line.containsItem(item):
                    line.setHighLight(True)
                else:
                    line.setHighLight(False)
        self.scene.update()
                
                
        # if isinstance(item, (QGraphicsLineItem, QGraphicsPolygonItem)):
        #     # The mouse is hovering over a line, so set the pen width to 5
        #     if isinstance(item, QGraphicsLineItem):
        #         pen = item.pen
        #     elif isinstance(item, QGraphicsPolygonItem):
        #         pen = item.pen()
        #     pen.setWidth(5)
        #     item.setPen(pen)
    
        #     # Print "hello" if this is a new line that the mouse is hovering over
        #     if item != self.last_hovered_line:
        #         print("hello")
        #         self.last_hovered_line = item
        # elif self.last_hovered_line is not None:
        #     # The mouse is not hovering over a line, so set the pen width back to 1
        #     pen = self.last_hovered_line.pen
        #     pen.setWidth(1)
        #     self.last_hovered_line.setPen(pen)
        #     self.last_hovered_line = None

class HoverableLine(QGraphicsLineItem):
    LINE_WIDTH = 'line_width'
    LINE_COLOR = 'line_color'
    
    MARKER_FACE_COLOR = 'marker_face_color'
    MARKER_LINE_COLOR = 'marker_line_color'
    MARKER_SIZE = 'marker_size'
    
    _style = {LINE_WIDTH: 1,
              LINE_COLOR: [255, 255, 255],
              MARKER_LINE_COLOR: [255, 0, 0],
              MARKER_FACE_COLOR: [255, 0, 0],
              MARKER_SIZE: 5}
    
    _highlight_style = {LINE_WIDTH: 5,
                        LINE_COLOR: [255, 255, 255],
                        MARKER_LINE_COLOR: [0, 255, 0],
                        MARKER_FACE_COLOR: [0, 255, 0],
                        MARKER_SIZE: 10}
    
    
    
    _highlight = False
    
    def __init__(self, x1, y1, x2, y2):
        super().__init__(x1, y1, x2, y2)
        print(x1, y1, x2, y2)
        # self.pen = pen
        # self.setPen(self.pen)
        self.setAcceptHoverEvents(True)

        # Create the polygon items for the markers
        self.marker1 = QGraphicsPolygonItem(self)
        self.marker2 = QGraphicsPolygonItem(self)

        # Update the line and markers to their initial positions
        #self.updateLine()
        self.updateMarkers()
        self.updateLine()

        #scene.addItem(self)
        
    def style(self):
        if self.highlight():
            return self._highlight_style
        else:
            return self._style
        
    def _markerBrush(self):
        style = self.style()

        face_color = QColor(*style[self.MARKER_FACE_COLOR])
        brush = QBrush(face_color, Qt.SolidPattern)
        return brush
    
    def _markerPen(self):
        style = self.style()
        line_color = QColor(*style[self.MARKER_LINE_COLOR])
        pen = QPen()
        pen.setColor(line_color)
        return pen
        
    def setHighLight(self, highlight):
        self._highlight = highlight
        self.updateLine()
        self.updateMarkers()
        
    def highlight(self):
        return self._highlight
    
    def containsItem(self, item):
        return item in (self.marker1, self.marker2, self)

    def updateLine(self):
        pass
        # # Calculate the angle and length of the line
        # dx = self.line().dx()
        # dy = self.line().dy()
        # angle = math.atan2(dy, dx)
        # length = math.sqrt(dx**2 + dy**2)

        # # Increase the length of the line to account for the markers
        # #length += 2 * self.style()[self.MARKER_SIZE]
        
        # #start = self.mapToScene(self.line().p1())
        # # Set the line with the new length
        # self.setLine(start.x(), start.y(), length * math.cos(angle), length * math.sin(angle))
        
    def setP1(self, p1):
        line = self.line()
        line.setP1(p1)
        self.setLine(line)
  
        self.updateMarkers()
    
    def setP2(self, p2):
        line = self.line()
        line.setP2(p2)
        self.setLine(line)
        self.updateMarkers()
        
     
        
        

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
        polygon_points = [
            QPointF(0, 0),
            QPointF(10, -5),
            QPointF(10, 5)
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


    # def hoverEnterEvent(self, event):
     
    #     self.pen.setWidth(5)
    #     self.setPen(self.pen)

    # def hoverLeaveEvent(self, event):
    #     self.pen.setWidth(1)
    #     self.setPen(self.pen)

    # def mousePressEvent(self, event):
    #     self.scene().removeItem(self)

    # def mouseMoveEvent(self, event):
    #     # Get the position of the mouse
    #     mouse_pos = event.pos()

    #     # Convert the position to scene coordinates
    #     scene_pos = self.scene().views()[0].mapToScene(mouse_pos)

    #     # Set the position of the line to the mouse position
    #     self.setLine(0, 0, scene_pos.x() - self.x(), scene_pos.y() - self.y())

    #     # Update the markers to match the new line position
    #     self.updateMarkers()


if __name__ == '__main__':
    app = QApplication([])
    
    
    project = '../example_projects/SmallProject/project.zip'

    model = Model.load_from_project_file(project)
    window = QMainWindow()
    widget = FloorplanView()
    widget.set_floorplan(imageio.imread('floorplan.png'))
    
    dosemap = Dosemapper().get_dosemap(model)
    
    widget.set_dosemap(dosemap)
    window.setCentralWidget(widget)

    
    window.show()
    app.exec_()
