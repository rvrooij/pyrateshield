import math

from PyQt5 import QtCore
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
#from pyrateshield.gui.models import Nuclear, CT, Xray, CriticalPoint, Wall, Shielding

import abc
import copy


from PyQt5.QtWidgets import 
MAX_VALUE = 999999999











class SourceEditWidget(QDialog):
    def __init__(self, model_layout, source, parent=None):
        super(SourceEditWidget, self).__init__(parent)

        self.source = source
        self.model_layout = model_layout

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        if isinstance(source, Nuclear):
            self.source_widget = NuclearSourceWidget(model_layout.Isotopes)
        elif isinstance(source, CT):
            self.source_widget = CTSourceWidget()
        elif isinstance(source, Xray):
            self.source_widget = XraySourceWidget()

        self.source_widget.set_values(source)

        saveBtn = QPushButton("Save", self)
        saveBtn.clicked.connect(self.saveBtn_callback)

        cancelBtn = QPushButton("Cancel")
        cancelBtn.clicked.connect(self.cancelBtn_callback)

        hbox = QHBoxLayout()
        hbox.addWidget(saveBtn)
        hbox.addWidget(cancelBtn)

        vbox = QVBoxLayout()
        vbox.addWidget(self.source_widget)
        vbox.addLayout(hbox)
        self.setLayout(vbox)

    def saveBtn_callback(self):
        new_source = self.source_widget.get_source_object()
        index = self.model_layout.Sources.index(self.source)
        self.model_layout.Sources[index] = new_source
        self.close()

    def cancelBtn_callback(self):
        self.close()








class ShieldingCreationWidget(QWidget):
    done = pyqtSignal()
    updateShieldingSignal = QtCore.pyqtSignal()
    def __init__(self, parentlayout, parent=None):
        super(ShieldingCreationWidget, self).__init__(parent)

        self.layout = parentlayout

        self.clrPicker = QPushButton("Open color dialog", self)
        self.clrPicker.clicked.connect(self.on_click)

        colorBox = QLineEdit()
        self.ColorBox = colorBox
        self.ColorBox.clear()

        self.cb_label =QLabel("Material 1")
        self.cb_input = QComboBox()
        materials = self.layout.BaseMaterials.keys()
        self.cb_input.addItems(materials)
        self.cb_input.setCurrentIndex(-1)

        self.mat_1_label = QLabel("Material 1 thickness (cm)")
        self.mat_1_input = QDoubleSpinBox()
        self.mat_1_input.setValue(0)

        self.cb_2_label = QLabel("Material 2")
        self.cb_2_input = QComboBox()
        self.cb_2_input.addItem('')
        self.cb_2_input.addItems(materials)

        self.mat_2_label = QLabel("Material 2 thickness (cm)")
        self.mat_2_input = QDoubleSpinBox()

        self.lineWidth_label = QLabel("Line width (mm)")
        self.lineWidth = QDoubleSpinBox()
        self.lineWidth.setValue(3.2)

        self.confirm = QPushButton("Confirm")
        self.confirm.clicked.connect(self.createShielding)

        layout = QGridLayout()
        layout.setSpacing(5)

        layout.addWidget(self.cb_label, 0, 0)
        layout.addWidget(self.cb_input, 0, 1)
        layout.addWidget(self.mat_1_label, 1, 0)
        layout.addWidget(self.mat_1_input, 1, 1)
        layout.addWidget(self.cb_2_label, 2, 0)
        layout.addWidget(self.cb_2_input, 2, 1)
        layout.addWidget(self.mat_2_label, 3, 0)
        layout.addWidget(self.mat_2_input, 3, 1)
        layout.addWidget(self.clrPicker, 4, 0)
        layout.addWidget(self.ColorBox, 4, 1)
        layout.addWidget(self.lineWidth_label, 5, 0)
        layout.addWidget(self.lineWidth, 5, 1)
        layout.addWidget(self.confirm, 6, 0)

        self.setLayout(layout)
        self.setGeometry(300, 300, 350, 300)

    @pyqtSlot()
    def on_click(self):
        self.openColorDialog()

    def openColorDialog(self):
        color = QColorDialog.getColor()

        if color.isValid():
            self.ColorBox.setText(color.name())

    def createShielding(self):
        mat_1 = self.cb_input.currentText()
        mat_1_width = self.mat_1_input.value()
        mat_2 = self.cb_2_input.currentText()
        mat_2_width = self.mat_2_input.value()
        shieldingColor = self.ColorBox.text()
        line_width = self.lineWidth.value()
        if mat_1 == "":
            mat_1 = mat_2
            mat_1_width = mat_2_width
            mat_2 = ""
            mat_2_width = None

        shieldingName = mat_1 + str(mat_1_width)

        shielding_dict = {
            "Materials":
                [{
                    "BaseMaterial": mat_1,
                    "Thickness [cm]": mat_1_width
                }],
            "Name": shieldingName,
            "color": shieldingColor,
            "linewidth": line_width
        }

        if mat_2:
            shielding_dict["Materials"].append({
                        "BaseMaterial": mat_2,
                        "Thickness [cm]": mat_2_width
                    })
            shielding_dict['Name'] += '_' + self.cb_2_input.currentText() + str(self.mat_2_input.value())
            shieldingName += '_' + self.cb_2_input.currentText() + str(self.mat_2_input.value())

        self.cb_input.setCurrentIndex(-1)
        self.cb_2_input.setCurrentIndex(-1)
        self.mat_1_input.setValue(0)
        self.mat_2_input.setValue(0)
        self.ColorBox.setText('')
        if mat_1 == "" and mat_2 == "":
            print('Er zijn een aantal velden leeg!')
        else:
            materials = self.layout.BaseMaterials
            new_shielding = Shielding(shielding_dict, materials)
            self.layout.Shieldings[shieldingName] = new_shielding
            self.done.emit()



class CriticalPointEditWidget(QDialog):
    def __init__(self, parentlayout, index, critical_point, parent=None):
        super(CriticalPointEditWidget, self).__init__(parent)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        self.layout = parentlayout
        self.index = index
        self.critical_point = critical_point

        self.name_label = QLabel("Critical Point Name: ")
        self.name_input = QLineEdit()
        self.name_input.setText(self.critical_point.Name)

        self.occupancy_factor_label = QLabel("Occupancy Factor:")
        self.occupancy_factor_input = QDoubleSpinBox()
        self.occupancy_factor_input.setSingleStep(0.05)
        self.occupancy_factor_input.setRange(0, 1)
        self.occupancy_factor_input.setValue(self.critical_point.OccupancyFactor)

        self.position_label = QLabel("Position:")
        x = QSpinBox()
        x.setRange(-MAX_VALUE, MAX_VALUE)
        y = QSpinBox()
        y.setRange(-MAX_VALUE, MAX_VALUE)
        self.X = x
        self.Y = y
        self.X.setValue(self.critical_point.Position[0])
        self.Y.setValue(self.critical_point.Position[1])

        layout = QGridLayout()
        layout.setSpacing(5)

        layout.addWidget(self.name_label, 0, 0)
        layout.addWidget(self.name_input, 0, 1)

        layout.addWidget(self.occupancy_factor_label, 1, 0)
        layout.addWidget(self.occupancy_factor_input, 1, 1)

        layout.addWidget(self.position_label, 2, 0)
        coordinates_widget = QWidget()
        coordinates = QHBoxLayout(coordinates_widget)
        coordinates.addWidget(self.X)
        coordinates.addWidget(self.Y)
        layout.addWidget(coordinates_widget, 2, 1)

        edit_btn = QPushButton('Edit Critical Point', self)
        edit_btn.clicked.connect(self.edit_critical_point)

        delete_btn = QPushButton("Delete Critical Point")
        delete_btn.clicked.connect(self.delete_critical_point)

        layout.addWidget(edit_btn, 3, 0)
        layout.addWidget(delete_btn, 3, 1)
        self.setLayout(layout)

    @pyqtSlot(list)
    def set_position(self, coords):
        self.X.setValue(coords[0])
        self.Y.setValue(coords[1])

    def edit_critical_point(self):
        name = self.name_input.text()
        occupancy_factor = self.occupancy_factor_input.value()
        coordinates = [self.X.value(), self.Y.value()]

        critical_point_dict = {
            "Name": name,
            "Occupancy Factor": occupancy_factor,
            "Position": coordinates
        }

        new_critical_point = CriticalPoint(critical_point_dict)
        self.layout.CriticalPoints[self.index] = new_critical_point
        self.close()

    def delete_critical_point(self):
        del self.layout.CriticalPoints[self.index]
        self.close()





class WallEditWidget(QDialog):
    def __init__(self, parentlayout, index, wall, parent=None):
        super(WallEditWidget, self).__init__(parent)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        self.current_focus = 0
        self.layout = parentlayout
        self.index = index
        self.wall = wall

        self.shielding_label = QLabel("Choose shielding")
        self.shielding_input = QComboBox()
        shielding_names = self.layout.Shieldings.keys()
        self.shielding_input.addItems(shielding_names)
        for key, shielding in self.layout.Shieldings.items():
            pixmap = QPixmap(100, 100)
            pixmap.fill(QColor(shielding.Color))
            icon = QIcon(pixmap)
            self.shielding_input.setItemIcon(self.shielding_input.findText(key), icon)
        self.shielding_input.setCurrentIndex(self.shielding_input.findText(self.wall.Shielding.Name))

        self.position_label = QLabel("Add vertices")
        self.X1 = QSpinBox()
        self.X1.setRange(-MAX_VALUE, MAX_VALUE)
        self.X2 = QSpinBox()
        self.X2.setRange(-MAX_VALUE, MAX_VALUE)
        self.Y1 = QSpinBox()
        self.Y1.setRange(-MAX_VALUE, MAX_VALUE)
        self.Y2 = QSpinBox()
        self.Y2.setRange(-MAX_VALUE, MAX_VALUE)
        self.X1.setValue(self.wall.Vertices[0][0])
        self.X2.setValue(self.wall.Vertices[1][0])
        self.Y1.setValue(self.wall.Vertices[0][1])
        self.Y2.setValue(self.wall.Vertices[1][1])
        vertice1_button = QPushButton("Select point 1 on map")
        vertice2_button = QPushButton("Select point 2 on map")
        vertice1_button.clicked.connect(lambda: self.set_focus(1))
        vertice2_button.clicked.connect(lambda: self.set_focus(2))

        layout = QGridLayout()

        layout.addWidget(self.shielding_label, 1, 0)
        layout.addWidget(self.shielding_input, 1, 1)

        layout.addWidget(self.position_label, 2, 0)
        layout.addWidget(vertice1_button, 3, 0)
        vertice1 = QWidget()
        vertice1layout = QHBoxLayout(vertice1)
        vertice1layout.addWidget(self.X1)
        vertice1layout.addWidget(self.Y1)
        layout.addWidget(vertice1, 3, 1)

        layout.addWidget(vertice2_button, 4, 0)
        vertice2 = QWidget()
        vertice2layout = QHBoxLayout(vertice2)
        vertice2layout.addWidget(self.X2)
        vertice2layout.addWidget(self.Y2)
        layout.addWidget(vertice2, 4, 1)

        edit_btn = QPushButton('Edit Wall', self)
        edit_btn.clicked.connect(self.edit_wall)

        del_btn = QPushButton('Delete Wall', self)
        del_btn.clicked.connect(self.delete_wall)

        layout.addWidget(edit_btn, 5, 0)
        layout.addWidget(del_btn, 5, 1)
        self.setLayout(layout)
        self.setGeometry(300, 300, 350, 300)

    def edit_wall(self):
        shielding = self.shielding_input.currentText()
        vertices = [[self.X1.value(), self.Y1.value()], [self.X2.value(), self.Y2.value()]]

        dct = {
            Wall._ShieldingKey: shielding,
            Wall._VerticesKey: vertices
        }
        new_wall = Wall(dct, self.layout.Shieldings)
        self.layout.Walls[self.index] = new_wall
        self.close()

    def delete_wall(self):
        del self.layout.Walls[self.index]
        self.close()

    def set_focus(self, focus):
        self.current_focus = focus

    @pyqtSlot(list)
    def set_position(self, coords):
        if self.current_focus == 1:
            self.X1.setValue(coords[0])
            self.Y1.setValue(coords[1])
        if self.current_focus == 2:
            self.X2.setValue(coords[0])
            self.Y2.setValue(coords[1])


