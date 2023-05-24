import sys
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QSlider
from PyQt5.QtGui import QPixmap, QImage, QPainter, QColor
from PyQt5.QtCore import Qt

class ImageOverlay(QWidget):
    def __init__(self, parent=None):
        super(ImageOverlay, self).__init__(parent)
        self.setWindowTitle("Image Overlay")
        self.layout = QVBoxLayout()
        self.label = QLabel(self)
        self.slider = QSlider(Qt.Horizontal, self)
        self.slider.setMinimum(0)
        self.slider.setMaximum(100)
        self.slider.setValue(50)
        self.slider.setTickInterval(10)
        self.slider.setTickPosition(QSlider.TicksBelow)

        self.layout.addWidget(self.label)
        self.layout.addWidget(self.slider)
        self.setLayout(self.layout)

        self.slider.valueChanged.connect(self.update_alpha)

    def update_alpha(self, value):
        alpha = value / 100.0
        self.setWindowOpacity(alpha)

    def set_images(self, image1_path, image2_path):
        image1 = QPixmap(image1_path)
        image2 = QPixmap(image2_path)
        self.setFixedSize(image1.width(), image1.height())

        overlay_image = QImage(image1.size(), QImage.Format_ARGB32)
        overlay_image.fill(Qt.transparent)
        painter = QPainter(overlay_image)
        painter.setOpacity(0.5)  # Initial alpha value
        painter.drawPixmap(0, 0, image2)
        painter.end()
        
        combined_image = image1.toImage().convertToFormat(QImage.Format_ARGB32)
        for x in range(combined_image.width()):
            for y in range(combined_image.height()):
                alpha = overlay_image.pixelColor(x, y).alpha()
                pixel_color = combined_image.pixelColor(x, y)
                combined_image.setPixelColor(x, y, QColor(pixel_color.red(), pixel_color.green(), pixel_color.blue(), alpha))

        self.label.setPixmap(QPixmap.fromImage(combined_image))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    overlay = ImageOverlay()
    overlay.set_images("floorplan.png", "floorplan.png")
    overlay.show()
    sys.exit(app.exec_())
