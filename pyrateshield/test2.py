from PyQt5.QtWidgets import QMainWindow, QApplication, QGraphicsScene, QGraphicsView, QGraphicsLineItem, QGraphicsRectItem
from PyQt5.QtGui import QPen, QBrush, QColor, QMouseEvent
from PyQt5.QtCore import Qt, QPointF


            
            

class LineDrawingWidget(QMainWindow):
    def __init__(self):
        super().__init__()

        # Create the scene to hold the line drawing
        self.scene = GraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.setCentralWidget(self.view)

        # Create a pen for the line
        self.pen = QPen(Qt.black, 1, Qt.SolidLine)

        # Connect the mouse press and mouse move events to the relevant methods
        self.view.mousePressEvent = self.mousePressEvent
        self.view.mouseMoveEvent = self.mouseMoveEvent

        # Keep track of whether the first point has been selected yet
        self.first_point_selected = False

        # Store the last line that the mouse hovered over
        self.last_hovered_line = None

    def mousePressEvent(self, event: QMouseEvent):
        # Get the position of the mouse click
        click_pos = event.pos()

        # Convert the position to scene coordinates
        scene_pos = self.view.mapToScene(click_pos)

        if not self.first_point_selected:
            # This is the first click, so store the point as the start of the line
            self.start_point = scene_pos
            self.first_point_selected = True
        else:
            # This is the second click, so draw the line
            #line = self.HoverableLine(self.start_point.x(), self.start_point.y(), scene_pos.x(), scene_pos.y(), self.pen, self.scene)
            self.line = MarkerLine(self.start_point.x(), self.start_point.y(), scene_pos.x(), scene_pos.y(), self.pen, self.scene)
            print(self.line)
            self.first_point_selected = False
            print('add')
            self.scene.addLine(self.line.line())
            self.scene.update()
            self.scene.render()
            
class Marker(QGraphicsRectItem):
    def __init__(self, x, y):
        super().__init__(-5, -5, 10, 10)
        self.setBrush(QBrush(QColor(255, 0, 0)))
        self.setPen(QPen(Qt.NoPen))
        self.setFlag(QGraphicsRectItem.ItemIsMovable, True)
        self.setPos(x, y)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        gline = self.parentItem()
        if gline:
            line = gline.line() #getCoords()
            # print(line_coords)
            #startX, startY, endX, endY = line_coords[0], line_coords[1], line_coords[2], line_coords[3]
            #p1 = QPointF(startX, startY)
            #p2 = QPointF(endX, endY)
            #p1, p2 = line.line()
            if self is gline.start_marker:
                gline.setLine(self.scenePos().x(), self.scenePos().y(), line.p2().x(), line.p2().y())
            elif self is gline.end_marker:
                gline.setLine(line.p1().x(), line.p1().y(), self.scenePos().x(), self.scenePos().y())


class MarkerLine(QGraphicsLineItem):
    def __init__(self, x1, y1, x2, y2, pen=None, scene=None):
        super().__init__(x1, y1, x2, y2)
        self.pen = pen
        self.scene = scene
        self.setPen(QPen(QColor(0, 0, 0), 2))
        self.start_marker = Marker(x1, y1)
        self.end_marker = Marker(x2, y2)
        self.end_marker.setParentItem(self)
        self.start_marker.setParentItem(self)
        self.setAcceptHoverEvents(True)
        print(self.line().p1(), self.line().p2())

    def mousePressEvent(self, event):
        print('press on marker')
        super().mousePressEvent(event)
        self.start_marker.setBrush(QBrush(QColor(0, 255, 0)))
        self.end_marker.setBrush(QBrush(QColor(0, 255, 0)))

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        self.start_marker.setBrush(QBrush(QColor(255, 0, 0)))
        self.end_marker.setBrush(QBrush(QColor(255, 0, 0)))


class GraphicsScene(QGraphicsScene):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSceneRect(0, 0, 500, 500)
        self.addItem(MarkerLine(100, 100, 400, 400))


if __name__ == '__main__':
    app = QApplication([])
    view = LineDrawingWidget()
    view = QGraphicsView()
    scene = GraphicsScene()
    #view.view.setScene(scene)
    view.show()
    app.exec_()
