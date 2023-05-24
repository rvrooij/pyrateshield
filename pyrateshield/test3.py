import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QGraphicsView, QGraphicsScene
from PyQt5.QtCore import Qt, QTimer, QPointF
from PyQt5.QtGui import QPainter, QColor, QPolygonF, QBrush
from PyQt5.QtCore import Qt

class MyWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Create the QGraphicsView and QGraphicsScene
        self.view = QGraphicsView(self)
        self.scene = QGraphicsScene(self)
        self.view.setScene(self.scene)
        self.setCentralWidget(self.view)

        # Create the QPolygonF
        self.polygon = QPolygonF([
            QPointF(100, 100),
            QPointF(200, 100),
            QPointF(200, 200),
            QPointF(100, 200)
        ])

        # Create the polygon item and add it to the scene
        self.polygon_item = self.scene.addPolygon(self.polygon)

        # Set the initial color to red
        self.color = QColor(Qt.red)

        # Create a QTimer to change the color after two seconds
        self.timer = QTimer()
        self.timer.timeout.connect(self.change_color)
        self.timer.start(2000)  # 2000 milliseconds = 2 seconds

    def change_color(self):
        # Change the color to green
        self.color = QColor(Qt.green)
        self.polygon_item.setBrush(QBrush(self.color))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())
