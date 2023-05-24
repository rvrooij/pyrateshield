import sys
import numpy as np
from PyQt5.QtWidgets import QApplication, QGraphicsScene, QGraphicsView
from PyQt5.QtGui import QImage, QPixmap, QPainter
from PyQt5.QtCore import Qt, QPoint
import imageio
def numpy_array_to_qimage(numpy_array):
    height, width, channel = numpy_array.shape
    bytes_per_line = channel * width
    qimage = QImage(numpy_array.data, width, height, bytes_per_line, QImage.Format_RGB888)
    #qpixmap = QPixmap.fromImage(qimage)
    return qimage

if __name__ == "__main__":
    app = QApplication(sys.argv)
    np_image = imageio.imread('dosemap.png')
    # Create a numpy array
    #image_array = np.zeros((100, 100, 4), dtype=np.uint8)# Example numpy array of shape (100, 100, 3) with black pixels

    X, Y, Z = np.meshgrid(np.arange(0, 100), np.arange(0, 100), np.arange(0, 4))
    X = X / np.max(X)
    X *= 255
    # Convert numpy array to QPixmap
    X=np_image[..., :3]
    pixmap = QPixmap(X.shape[1], X.shape[0])
    
    image = numpy_array_to_qimage(X)
    
    painter = QPainter(pixmap)
    painter.drawImage(QPoint(0,0), image)
    painter.end()

    # Create a graphics scene and add the pixmap
    scene = QGraphicsScene()
    scene.addPixmap(pixmap)

    # Create a graphics view and set the scene
    view = QGraphicsView(scene)

    # Show the graphics view
    view.show()

    sys.exit(app.exec_())
