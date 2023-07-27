import sys
from PyQt5.QtWidgets import QApplication, QGraphicsScene, QGraphicsView, QGraphicsEllipseItem, QGraphicsPixmapItem
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap

class MyEllipseItem(QGraphicsEllipseItem):
    def itemChange(self, change, value):
        if change == QGraphicsEllipseItem.ItemPositionChange:
            print("Position: ({}, {})".format(value.x(), value.y()))
        return super().itemChange(change, value)

app = QApplication(sys.argv)
scene = QGraphicsScene()
view = QGraphicsView(scene)

# Create and set the background QPixmap
background_pixmap = QPixmap("../dosemap.png")
background_item = QGraphicsPixmapItem(background_pixmap)
scene.addItem(background_item)

# Create the QGraphicsEllipseItem
ellipse_item = MyEllipseItem(50, 50, 100, 50)  # x, y, width, height
ellipse_item.setBrush(Qt.blue)
ellipse_item.setPen(Qt.black)
ellipse_item.setFlag(QGraphicsEllipseItem.ItemIsMovable)
ellipse_item.setFlag(QGraphicsEllipseItem.ItemSendsGeometryChanges)  # Add this flag

# Add the QGraphicsEllipseItem on top of the QPixmap
scene.addItem(ellipse_item)

view.show()
sys.exit(app.exec_())
import sys
from PyQt5.QtWidgets import QApplication, QGraphicsScene, QGraphicsView, QGraphicsRectItem
from PyQt5.QtGui import QBrush, QColor, QPen
from PyQt5.QtCore import Qt

class SolidSquareItem(QGraphicsRectItem):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size)
        self.setBrush(QBrush(Qt.blue))  # Set the fill color
        self.setPen(QPen(Qt.black))     # Set the outline color

app = QApplication(sys.argv)
scene = QGraphicsScene()
view = QGraphicsView(scene)

# Create a custom QGraphicsRectItem representing a solid square
square_item = SolidSquareItem(50, 50, 100)  # x, y, size

scene.addItem(square_item)

view.show()
sys.exit(app.exec_())

{'ItemPositionChange': 0,
 'ItemCoordinateCache': 1,
 'ItemIsMovable': 1,
 'ItemMatrixChange': 1,
 'ItemIsSelectable': 2,
 'ItemVisibleChange': 2,
 'ItemEnabledChange': 3,
 'ItemIsFocusable': 4,
 'ItemSelectedChange': 4,
 'ItemParentChange': 5,
 'ItemChildAddedChange': 6,
 'ItemChildRemovedChange': 7,
 'ItemClipsToShape': 8,
 'ItemTransformChange': 8,
 'ItemPositionHasChanged': 9,
 'ItemTransformHasChanged': 10,
 'ItemSceneChange': 11,
 'ItemVisibleHasChanged': 12,
 'ItemEnabledHasChanged': 13,
 'ItemSelectedHasChanged': 14,
 'ItemParentHasChanged': 15,
 'ItemClipsChildrenToShape': 16,
 'ItemSceneHasChanged': 16,
 'ItemCursorChange': 17,
 'ItemCursorHasChanged': 18,
 'ItemToolTipChange': 19,
 'ItemToolTipHasChanged': 20,
 'ItemFlagsChange': 21,
 'ItemFlagsHaveChanged': 22,
 'ItemZValueChange': 23,
 'ItemZValueHasChanged': 24,
 'ItemOpacityChange': 25,
 'ItemOpacityHasChanged': 26,
 'ItemScenePositionHasChanged': 27,
 'ItemRotationChange': 28,
 'ItemRotationHasChanged': 29,
 'ItemScaleChange': 30,
 'ItemScaleHasChanged': 31,
 'ItemIgnoresTransformations': 32,
 'ItemTransformOriginPointChange': 32,
 'ItemTransformOriginPointHasChanged': 33,
 'ItemIgnoresParentOpacity': 64,
 'ItemDoesntPropagateOpacityToChildren': 128,
 'ItemStacksBehindParent': 256,
 'ItemUsesExtendedStyleOption': 512,
 'ItemHasNoContents': 1024,
 'ItemSendsGeometryChanges': 2048,
 'ItemAcceptsInputMethod': 4096,
 'ItemNegativeZStacksBehindParent': 8192,
 'ItemIsPanel': 16384,
 'ItemSendsScenePositionChanges': 65536,
 'ItemContainsChildrenInShape': 524288}