import sys
import imageio
from PyQt5.QtWidgets import QApplication, QGraphicsScene, QGraphicsView
from PyQt5.QtGui import QImage, QPixmap

# Load the PNG image using imageio
image_path = "dosemap.png"
image = imageio.imread(image_path)
image = image[..., 0:3]
image = image[..., ::-1]

# Create a QApplication instance
app = QApplication(sys.argv)

# Create a QGraphicsScene to display the image
scene = QGraphicsScene()

# Convert the image to QImage
height, width, channel = image.shape
bytes_per_line = 3 * width
q_image = QImage(image, width, height, bytes_per_line, QImage.Format_RGB888)

# Create a QGraphicsPixmapItem with the image
pixmap = QPixmap.fromImage(q_image)
pixmap_item = scene.addPixmap(pixmap)

# Create a QGraphicsView to display the scene
view = QGraphicsView(scene)
view.show()

# Run the event loop
sys.exit(app.exec_())