# -*- coding: utf-8 -*-
"""
Created on Wed Aug  2 11:54:13 2023

@author: r757021
"""

import sys
from PyQt5.QtWidgets import (QApplication, QGraphicsScene, QGraphicsView, 
                             QGraphicsEllipseItem, QGraphicsItem, QGraphicsRectItem,
                             QGraphicsTextItem, QGraphicsLineItem, QMainWindow, QGraphicsPixmapItem,
                             QGraphicsItemGroup)
from PyQt5.QtGui import QPen, QColor, QBrush, QFontMetricsF, QFont, QTransform, QPixmap, QPainter
from PyQt5.QtCore import Qt
from PyQt5.QtCore import QRectF, QPointF, QPoint

class Legend(QGraphicsScene):
    # PIXELS
    # DPI             = [,
    #                    ]
    # SPACING         = [0.1 * DPI[0], 0 * DPI[1]]
    # OFFSET          = [0, 0]    
    # MARGIN          = [0.1 *DPI[0], 0.1 * DPI[1]]
    FONT_SIZE       = 10
    
    # LINE_LENGTH     = 0.5 * DPI[0]
    # TEXT_LENGTH     = 1 * DPI[0]
    
    _pos = None
    
    # BOTTOM_RIGHT    = 'bottom_right'
    # TOP_LEFT        = 'top_left'
    # TOP_RIGHT       = 'top_right'
    # BOTTOM_LEFT     = 'bottom_left'
    
    # _location = BOTTOM_RIGHT
    
    def __init__(self, model=None):
        self.model = model
       
        super().__init__()

        self.drawItems()
    
    def dpiX(self):
        return QApplication.desktop().physicalDpiX()
    
    def dpiY(self):
        return QApplication.desktop().physicalDpiY()
    
    def spacingX(self):
        return 0.1 * self.dpiX()
    
    def spacingY(self):
        return 0.1 * self.dpiY()
    
    def marginX(self):
        return 0.1 * self.dpiX()
    
    def marginY(self):
        return 0.1 * self.dpiY()
    
    def lineLength(self):
        return 0.5 * self.dpiX()

    def left(self):
        return 0.2 * self.dpiX()
    
    def top(self):
        return 0.2 * self.dpiY()
            
    def font(self):
        font = QFont()
        font.setPointSizeF(self.FONT_SIZE)
        return font

    def drawItems(self):
        self.clear()
        self.drawLines()
        self.addItem(self._rect())
        self.setSceneRect(self.itemsBoundingRect())

    def _rect(self):
        bounds = self.itemsBoundingRect()
      
        rect = QGraphicsRectItem(bounds.x() - self.marginX(),
                                 bounds.y() - self.marginY(),
                                 bounds.width() + 2 * self.marginX(),
                                 bounds.height() + 2 * self.marginY())
                                        
        rect.setZValue(30)
        brush = QBrush()
        brush.setColor(QColor(255, 255, 255, 200))
        brush.setStyle(Qt.SolidPattern)
        rect.setBrush(brush)
        return rect
    
    def _linePen(self, style, color, width):
        style = self.model.get_qt_linestyle(style)
        color = self.model.get_qt_color(color)
        
        pen = QPen()
        pen.setColor(color)
        pen.setStyle(style)
        pen.setWidthF(width*self.dpiX()/72)
        return pen

    
    def entry(self, msv, color, style, linewidth, row):                               
        ll      = self.lineLength()
        sx, sy  = self.spacingX(), self.spacingY()
        
        text = QGraphicsTextItem(str(msv) + ' mSv')
        text.setFont(self.font())
        th = text.boundingRect().height()
        
        text.setPos(ll + sx, row * th + (row-1) * sy)
        
        ly = text.pos().y() + 0.5 * th  
        line = QGraphicsLineItem(0, ly, ll, ly)
        line.setPen(self._linePen(style, color, linewidth))
     
        text.setZValue(31)
        line.setZValue(31)
        
        return line, text
        
    
    def drawLines(self):    
        for i, line in enumerate(self.model.contour_lines):
            msv, color, style, linewidth, enabled = line
            if not enabled: continue
            line, text = self.entry(msv, color, style, linewidth, i)
        
            self.addItem(text)
            self.addItem(line)
            
    
    


# class View(QGraphicsView):
#     def __init__(self, *args, model=None, **kwargs):
#         scene = QGraphicsScene()
#         self.legend = Legend(model=model)
#         super().__init__(scene, *args, **kwargs)
        
#         self.bkg = QGraphicsPixmapItem(QPixmap("floorplan.png"))
#         self.scene().addItem(self.bkg)
        
    



#     def paintEvent(self, ev):
#         super().paintEvent(ev)
#         if self.legend:
#             self.paintLegend()

#     def paintLegend(self):
#         p = QPainter(self.viewport())
#         p.setRenderHints(self.renderHints())
#         self.legend.render(p, QRectF(self.legend.left(), self.legend.top(), self.legend.width(), self.legend.height()))
        
#     # def legendRect(self):
#     #     if self.legend is None:
#     #         return QRect()
#     #     else:
#     #         view_rect = self.viewport().rect())
            

#     def overlayChanged(self):
#         self.update()
        
    
#     def wheelEvent(self, event):
#         zoom_in_factor = 1.05
#         zoom_out_factor = 0.95
#         zoom_steps = 10

#         angle = event.angleDelta().y() / 8
#         steps = angle / 15

#         if steps > 0:
#             for _ in range(zoom_steps):
#                 zoom_factor = self.zoomFactor() * zoom_in_factor
#         else:
#             for _ in range(zoom_steps):
#                 zoom_factor = self.zoomFactor() * zoom_out_factor
        
#         zoom_factor = max(0.1, min(zoom_factor, 50.0))
        
#         self.setTransform(QTransform().scale(zoom_factor, zoom_factor))

      
#     def zoomFactor(self):
#         return self.transform().m11()
#     def visibleRect(self):
#         return self.mapToScene(self.viewport().rect()).boundingRect()
        

# if __name__ == "__main__":
#     from pyrateshield.model import Model
#     project = '../../example_projects/SmallProject/project.zip'

#     model = Model.load_from_project_file(project)
    
#     app = QApplication(sys.argv)

    



    
    

#     view = View(model=model.dosemap_style)
    
    
#     #group.addToGroup(ellipse_item1)
#    # group.addToGroup(ellipse_item2)

    
#     #scene.removeItem(legend)

    
    
   
    
#     window = QMainWindow()
#     window.setCentralWidget(view)
#     window.resize(1920, 1080)
#     window.show()

#     sys.exit(app.exec_())
    