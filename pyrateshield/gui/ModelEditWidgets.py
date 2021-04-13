import math

from PyQt5 import QtCore
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from pyrateshield.gui.models import Nuclear, CT, Xray, CriticalPoint, Wall

MAX_VALUE = 999999999

class SourceCreationWidget(QWidget):
    done = pyqtSignal()

    def __init__(self, parentlayout, sourcetype, parent=None):
        super(SourceCreationWidget, self).__init__(parent)

        self.layout = parentlayout
        self.sourcetype = sourcetype

        self.source_name = QLineEdit()

        self.exposure_duration = QDoubleSpinBox()
        self.exposure_duration.setRange(0, MAX_VALUE)
        self.exposure_duration.clear()

        self.activity = QSpinBox()
        self.activity.setRange(0, MAX_VALUE)
        self.activity.clear()

        self.isotope_input = QComboBox()
        isotope_names = self.layout.get_isotope_names()
        self.isotope_input.addItems(isotope_names)
        self.isotope_input.setCurrentIndex(-1)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, MAX_VALUE)
        self.quantity_input.clear()

        self.kVp = QComboBox()

        self.DAP = QSpinBox()
        self.DAP.setRange(0, MAX_VALUE)
        self.DAP.clear()

        self.BodyPart = QComboBox()
        self.BodyPart.addItems(["Body", "Head"])
        self.BodyPart.setCurrentIndex(-1)

        self.DLP = QSpinBox()
        self.DLP.setRange(0, MAX_VALUE)
        self.DLP.clear()

        self.decay_correction = QCheckBox(Nuclear._DecayCorrectionKey)

        x = QSpinBox()
        x.setRange(-MAX_VALUE, MAX_VALUE)
        y = QSpinBox()
        y.setRange(-MAX_VALUE, MAX_VALUE)
        self.X = x
        self.Y = y
        self.X.clear()
        self.Y.clear()

        grid = QGridLayout()
        grid.setSpacing(5)

        if sourcetype == "NM":
            grid.addWidget(QLabel(Nuclear._NameKey), 1, 0)
            grid.addWidget(self.source_name, 1, 1)

            grid.addWidget(QLabel(Nuclear._QuantityKey), 2, 0)
            grid.addWidget(self.quantity_input, 2, 1)

            grid.addWidget(QLabel(Nuclear._ActivityKey), 3, 0)
            grid.addWidget(self.activity, 3, 1)

            grid.addWidget(QLabel(Nuclear._IsotopeKey), 4, 0)
            grid.addWidget(self.isotope_input, 4, 1)

            grid.addWidget(QLabel(Nuclear._DurationKey), 5, 0)
            grid.addWidget(self.exposure_duration, 5, 1)

            grid.addWidget(self.decay_correction, 6, 0)

            grid.addWidget(QLabel(Nuclear._PositionKey), 7, 0)
            grid.addWidget(self.X, 7, 1)
            grid.addWidget(self.Y, 7, 2)
        if sourcetype == "Xray":
            grid.addWidget(QLabel(Xray._NameKey), 1, 0)
            grid.addWidget(self.source_name, 1, 1)

            grid.addWidget(QLabel(Xray._QuantityKey), 2, 0)
            grid.addWidget(self.quantity_input, 2, 1)

            self.kVp.addItems(['30', '50', '70', '100', '125', '150'])
            grid.addWidget(QLabel(Xray._kVpKey), 3, 0)
            self.kVp.setCurrentIndex(-1)
            grid.addWidget(self.kVp, 3, 1)

            grid.addWidget(QLabel(Xray._DAPKey), 4, 0)
            grid.addWidget(self.DAP, 4, 1)

            grid.addWidget(QLabel(''), 5, 0)

            grid.addWidget(QLabel(''), 6, 0)

            grid.addWidget(QLabel("Locatie"), 7, 0)
            grid.addWidget(self.X, 7, 1)
            grid.addWidget(self.Y, 7, 2)
        if sourcetype == "CT":
            grid.addWidget(QLabel(CT._NameKey), 1, 0)
            grid.addWidget(self.source_name, 1, 1)

            grid.addWidget(QLabel(CT._QuantityKey), 2, 0)
            grid.addWidget(self.quantity_input, 2, 1)

            self.kVp.addItems(['100', '120'])
            grid.addWidget(QLabel(CT._kVpKey), 3, 0)
            self.kVp.setCurrentIndex(-1)
            grid.addWidget(self.kVp, 3, 1)

            grid.addWidget(QLabel(CT._DLPKey), 4, 0)
            grid.addWidget(self.DLP, 4, 1)

            grid.addWidget(QLabel(CT._BodyPartKey), 5, 0)
            grid.addWidget(self.BodyPart, 5, 1)

            grid.addWidget(QLabel(''), 6, 0)

            grid.addWidget(QLabel(CT._PositionKey), 7, 0)
            grid.addWidget(self.X, 7, 1)
            grid.addWidget(self.Y, 7, 2)

        apply_btn = QPushButton('Create Source', self)
        apply_btn.clicked.connect(self.create_source)

        grid.addWidget(apply_btn, 8, 0)
        self.setLayout(grid)
        self.setGeometry(300, 300, 350, 300)

    @pyqtSlot(list)
    def set_position(self, coords):
        self.X.setValue(coords[0])
        self.Y.setValue(coords[1])

    def return_source_name(self):
        return self.source_name.text()

    def return_duration(self):
        return self.exposure_duration.value()

    def return_activity(self):
        return self.activity.value()

    def return_isotope(self):
        return self.isotope_input.currentText()

    def return_quantity(self):
        return self.quantity_input.value()

    def return_decay_correction(self):
        return self.decay_correction.isChecked()

    def return_position(self):
        return [int(self.X.value()), int(self.Y.value())]

    def return_kVp(self):
        return int(self.kVp.currentText())

    def return_DAP(self):
        return self.DAP.value()

    def return_DLP(self):
        return self.DLP.value()

    def return_body_part(self):
        return self.BodyPart.currentText()

    def create_source(self):
        source = None
        error_message = ''
        if self.source_name.text() == '':
            error_message += "Source must have a name \n"
        if self.sourcetype == "NM":
            source = self.create_NM_source()
        if self.sourcetype == "CT":
            source = self.create_CT_source()
        if self.sourcetype == "Xray":
            source = self.create_Xray_source()

        if error_message == '':
            self.layout.Sources.append(source)
            self.clear_fields()
            self.done.emit()
        else:
            error = QMessageBox()
            error_message += "Edit your mistakes and try again"
            error.setText(error_message)
            error.exec_()

    def clear_fields(self):
        self.source_name.clear()
        self.exposure_duration.clear()
        self.activity.clear()
        self.isotope_input.setCurrentIndex(-1)
        self.quantity_input.clear()
        self.DAP.clear()
        self.DLP.clear()
        self.kVp.clear()
        self.X.clear()
        self.Y.clear()

    def create_NM_source(self):
        nm_dict = {
            Nuclear._NameKey: self.return_source_name(),
            Nuclear._DurationKey: self.return_duration(),
            Nuclear._ActivityKey: self.return_activity(),
            Nuclear._IsotopeKey: self.return_isotope(),
            Nuclear._QuantityKey: self.return_quantity(),
            Nuclear._DecayCorrectionKey: self.return_decay_correction(),
            Nuclear._PositionKey: self.return_position()
        }
        return Nuclear(nm_dict, self.layout.Isotopes)

    def create_CT_source(self):
        ct_dict = {
            CT._NameKey: self.return_source_name(),
            CT._BodyPartKey: self.return_body_part(),
            CT._DLPKey: self.return_DLP(),
            CT._QuantityKey: self.return_quantity(),
            CT._kVpKey: self.return_kVp(),
            CT._PositionKey: self.return_position()
        }
        return CT(ct_dict)

    def create_Xray_source(self):
        xray_dict = {
            Xray._NameKey: self.return_source_name(),
            Xray._DAPKey: self.return_DAP(),
            Xray._QuantityKey: self.return_quantity(),
            Xray._kVpKey: self.return_kVp(),
            Xray._PositionKey: self.return_position()
        }
        return Xray(xray_dict)

    @staticmethod
    def getData(parent=None):
        dialog = SourceEditWidget(parent)
        dialog.exec_()
        return [dialog.return_source_name(), dialog.return_duration(), dialog.return_activity(),
                dialog.return_isotope(), dialog.return_quantity(), dialog.return_decay_correction(),
                dialog.return_position()]


class SourceEditWidget(QDialog):
    def __init__(self, index, source, parentlayout, parent=None):
        super(SourceEditWidget, self).__init__(parent)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        self.layout = parentlayout
        self.index = index
        self.oldsource = source

        self.source_name = QLineEdit()

        self.exposure_duration = QDoubleSpinBox()
        self.exposure_duration.setRange(0, MAX_VALUE)
        self.exposure_duration.clear()

        self.activity = QSpinBox()
        self.activity.setRange(0, MAX_VALUE)
        self.activity.clear()

        self.isotope_input = QComboBox()
        isotope_names = self.layout.get_isotope_names()
        self.isotope_input.addItems(isotope_names)
        self.isotope_input.setCurrentIndex(-1)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, MAX_VALUE)
        self.quantity_input.clear()

        self.kVp = QComboBox()

        self.DAP = QDoubleSpinBox()
        self.DAP.setRange(0, MAX_VALUE)
        self.DAP.clear()

        self.BodyPart = QComboBox()
        self.BodyPart.addItems(["Body", "Head"])
        self.BodyPart.setCurrentIndex(-1)

        self.DLP = QDoubleSpinBox()
        self.DLP.setRange(0, MAX_VALUE)
        self.DLP.clear()

        self.decay_correction = QCheckBox(Nuclear._DecayCorrectionKey)

        x = QSpinBox()
        x.setRange(-MAX_VALUE, MAX_VALUE)
        y = QSpinBox()
        y.setRange(-MAX_VALUE, MAX_VALUE)
        self.X = x
        self.Y = y
        self.X.clear()
        self.Y.clear()

        grid = QGridLayout()
        grid.setSpacing(5)

        if isinstance(source, Nuclear):
            grid.addWidget(QLabel('Source Name'), 1, 0)
            self.source_name.setText(source.Name)
            grid.addWidget(self.source_name, 1, 1)

            grid.addWidget(QLabel(Nuclear._QuantityKey), 2, 0)
            self.quantity_input.setValue(source.Quantity)
            grid.addWidget(self.quantity_input, 2, 1)

            grid.addWidget(QLabel(Nuclear._ActivityKey), 3, 0)
            self.activity.setValue(source.Activity)
            grid.addWidget(self.activity, 3, 1)

            grid.addWidget(QLabel(Nuclear._IsotopeKey), 4, 0)
            self.isotope_input.setCurrentIndex(self.isotope_input.findText(source.Isotope.Name))
            grid.addWidget(self.isotope_input, 4, 1)

            grid.addWidget(QLabel(Nuclear._DurationKey), 5, 0)
            self.exposure_duration.setValue(source.Duration)
            grid.addWidget(self.exposure_duration, 5, 1)

            self.decay_correction.setChecked(source.ApplyDecayCorrection)
            grid.addWidget(self.decay_correction, 6, 0)

            grid.addWidget(QLabel(Nuclear._PositionKey), 7, 0)
            self.X.setValue(source.Position[0])
            self.Y.setValue(source.Position[1])
            grid.addWidget(self.X, 7, 1)
            grid.addWidget(self.Y, 7, 2)

        if isinstance(source, Xray):
            grid.addWidget(QLabel(Xray._NameKey), 1, 0)
            self.source_name.setText(source.Name)
            grid.addWidget(self.source_name, 1, 1)

            grid.addWidget(QLabel(Xray._QuantityKey), 2, 0)
            self.quantity_input.setValue(source.Quantity)
            grid.addWidget(self.quantity_input, 2, 1)

            self.kVp.addItems(['30', '50', '70', '100', '125', '150'])
            grid.addWidget(QLabel(Xray._kVpKey), 3, 0)
            self.kVp.setCurrentIndex(self.kVp.findText(str(source.kVp)))
            grid.addWidget(self.kVp, 3, 1)

            grid.addWidget(QLabel(Xray._DAPKey), 4, 0)
            self.DAP.setValue(source.DAP)
            grid.addWidget(self.DAP, 4, 1)

            grid.addWidget(QLabel(''), 5, 0)

            grid.addWidget(QLabel(''), 6, 0)

            grid.addWidget(QLabel("Locatie"), 7, 0)
            self.X.setValue(source.Position[0])
            self.Y.setValue(source.Position[1])
            grid.addWidget(self.X, 7, 1)
            grid.addWidget(self.Y, 7, 2)

        if isinstance(source, CT):
            grid.addWidget(QLabel("Name"), 1, 0)
            self.source_name.setText(source.Name)
            grid.addWidget(self.source_name, 1, 1)

            grid.addWidget(QLabel(CT._QuantityKey), 2, 0)
            self.quantity_input.setValue(source.Quantity)
            grid.addWidget(self.quantity_input, 2, 1)

            self.kVp.addItems(['100', '120'])
            grid.addWidget(QLabel(CT._kVpKey), 3, 0)
            self.kVp.setCurrentIndex(self.kVp.findText(str(source.kVp)))
            grid.addWidget(self.kVp, 3, 1)

            grid.addWidget(QLabel(CT._DLPKey), 4, 0)
            self.DLP.setValue(source.DLP)
            grid.addWidget(self.DLP, 4, 1)

            grid.addWidget(QLabel(CT._BodyPartKey), 5, 0)
            self.BodyPart.setCurrentIndex(self.BodyPart.findText(source.BodyPart))
            grid.addWidget(self.BodyPart, 5, 1)

            grid.addWidget(QLabel(''), 6, 0)

            grid.addWidget(QLabel(CT._PositionKey), 7, 0)
            self.X.setValue(source.Position[0])
            self.Y.setValue(source.Position[1])
            grid.addWidget(self.X, 7, 1)
            grid.addWidget(self.Y, 7, 2)

        editBtn = QPushButton('Edit Source', self)
        editBtn.clicked.connect(self.edit_source)

        deleteBtn = QPushButton("Delete source")
        deleteBtn.clicked.connect(self.delete_source)

        grid.addWidget(editBtn, 8, 0)
        grid.addWidget(deleteBtn, 8, 1)
        self.setLayout(grid)

    def return_source_name(self):
        return self.source_name.text()

    def return_duration(self):
        return self.exposure_duration.value()

    def return_activity(self):
        return self.activity.value()

    def return_isotope(self):
        return self.isotope_input.currentText()

    def return_quantity(self):
        return self.quantity_input.value()

    def return_decay_correction(self):
        return self.decay_correction.isChecked()

    def return_position(self):
        return [int(self.X.value()), int(self.Y.value())]

    def return_kVp(self):
        return int(self.kVp.currentText())

    def return_DAP(self):
        return self.DAP.value()

    def return_DLP(self):
        return self.DLP.value()

    def return_Body_Part(self):
        return self.BodyPart.currentText()

    @pyqtSlot(list)
    def set_position(self, coords):
        self.X.setValue(coords[0])
        self.Y.setValue(coords[1])

    def edit_source(self):
        source = None
        error_message = ''
        if self.source_name.text() == '':
            error_message += "Bron moet een naam hebben\n"
        if isinstance(self.oldsource, Nuclear):
            source = self.create_NM_source()
        if isinstance(self.oldsource, CT):
            source = self.create_CT_source()
        if isinstance(self.oldsource, Xray):
            source = self.create_Xray_source()

        if error_message == '':
            self.layout.Sources[self.index] = source
            self.close()
        else:
            error = QMessageBox()
            error_message += "Corrigeer de fouten en probeer opnieuw"
            error.setText(error_message)
            error.exec_()

    def delete_source(self):
        del self.layout.Sources[self.index]
        self.close()

    def clear_fields(self):
        self.source_name.clear()
        self.exposure_duration.clear()
        self.activity.clear()
        self.isotope_input.setCurrentIndex(-1)
        self.quantity_input.clear()
        self.DAP.clear()
        self.DLP.clear()
        self.kVp.clear()
        self.X.clear()
        self.Y.clear()

    def create_NM_source(self):
        nm_dict = {
            Nuclear._NameKey: self.return_source_name(),
            Nuclear._DurationKey: self.return_duration(),
            Nuclear._ActivityKey: self.return_activity(),
            Nuclear._IsotopeKey: self.return_isotope(),
            Nuclear._QuantityKey: self.return_quantity(),
            Nuclear._DecayCorrectionKey: self.return_decay_correction(),
            Nuclear._PositionKey: self.return_position()
        }
        return Nuclear(nm_dict, self.layout.Isotopes)

    def create_CT_source(self):
        ct_dict = {
            CT._NameKey: self.return_source_name(),
            CT._BodyPartKey: self.return_Body_Part(),
            CT._DLPKey: self.return_DLP(),
            CT._QuantityKey: self.return_quantity(),
            CT._kVpKey: self.return_kVp(),
            CT._PositionKey: self.return_position()
        }
        return CT(ct_dict)

    def create_Xray_source(self):
        xray_dict = {
            Xray._NameKey: self.return_source_name(),
            Xray._DAPKey: self.return_DAP(),
            Xray._QuantityKey: self.return_quantity(),
            Xray._kVpKey: self.return_kVp(),
            Xray._PositionKey: self.return_position()
        }
        return Xray(xray_dict)

    @staticmethod
    def getData(parent=None):
        dialog = SourceEditWidget(parent)
        dialog.exec_()
        return [dialog.return_source_name(), dialog.return_duration(), dialog.return_activity(),
                dialog.return_isotope(), dialog.return_quantity(), dialog.return_decay_correction(),
                dialog.return_position()]


class CriticalPointCreationWidget(QWidget):
    done = pyqtSignal()

    def __init__(self, parentlayout, parent=None):
        super(CriticalPointCreationWidget, self).__init__(parent)

        self.layout = parentlayout

        self.name_label = QLabel("Critical Point Name: ")
        self.name_input = QLineEdit()

        self.occupancy_factor_label = QLabel("Occupancy Factor:")
        self.occupancy_factor_input = QDoubleSpinBox()
        self.occupancy_factor_input.setSingleStep(0.05)
        self.occupancy_factor_input.setRange(0, 1)
        self.occupancy_factor_input.setValue(1)

        self.position_label = QLabel("Position:")
        x = QSpinBox()
        x.setRange(-MAX_VALUE, MAX_VALUE)
        y = QSpinBox()
        y.setRange(-MAX_VALUE, MAX_VALUE)
        self.X = x
        self.Y = y
        self.X.clear()
        self.Y.clear()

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

        applyBtn = QPushButton('Create Critical Point', self)
        applyBtn.clicked.connect(self.create_critical_point)

        layout.addWidget(applyBtn, 3, 0)
        self.setLayout(layout)
        self.setGeometry(300, 300, 350, 300)

    @pyqtSlot(list)
    def set_position(self, coords):
        self.X.setValue(coords[0])
        self.Y.setValue(coords[1])

    def create_critical_point(self):
        name = self.name_input.text()
        occupancy_factor = self.occupancy_factor_input.value()
        coordinates = [self.X.value(), self.Y.value()]

        critical_point_dict = {
            "Name": name,
            "Occupancy Factor": occupancy_factor,
            "Position": coordinates
        }

        new_critical_point = CriticalPoint(critical_point_dict)
        self.layout.CriticalPoints.append(new_critical_point)
        self.done.emit()
        self.name_input.clear()
        self.occupancy_factor_input.clear()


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


class WallCreationWidget(QWidget):
    done = pyqtSignal()

    def __init__(self, parentlayout, parent=None):
        super(WallCreationWidget, self).__init__(parent)

        self.current_focus = 0
        self.layout = parentlayout

        self.shielding_label = QLabel("Choose shielding")
        self.shielding_input = QComboBox()
        shielding_names = self.layout.Shieldings.keys()
        self.shielding_input.addItems(shielding_names)
        for key, shielding in self.layout.Shieldings.items():
            pixmap = QPixmap(100, 100)
            pixmap.fill(QColor(shielding.Color))
            icon = QIcon(pixmap)
            self.shielding_input.setItemIcon(self.shielding_input.findText(key), icon)
        self.shielding_input.setCurrentIndex(-1)

        self.vertice1label = QLabel("Start point of wall X/Y")
        self.vertice2label = QLabel("End point of wall X/Y")
        self.X1 = QSpinBox()
        self.X1.setRange(-MAX_VALUE, MAX_VALUE)
        self.X2 = QSpinBox()
        self.X2.setRange(-MAX_VALUE, MAX_VALUE)
        self.Y1 = QSpinBox()
        self.Y1.setRange(-MAX_VALUE, MAX_VALUE)
        self.Y2 = QSpinBox()
        self.Y2.setRange(-MAX_VALUE, MAX_VALUE)
        vertice1_button = QPushButton("Select start point of wall on map")
        vertice2_button = QPushButton("Select end point of wall on map")
        vertice1_button.clicked.connect(lambda: self.set_focus(1))
        vertice2_button.clicked.connect(lambda: self.set_focus(2))

        layout = QGridLayout()
        layout.setSpacing(5)
        layout.addWidget(self.shielding_label, 1, 0)
        layout.addWidget(self.shielding_input, 1, 1)

        layout.addWidget(self.vertice1label, 2, 0)
        vertice1 = QWidget()
        vertice1layout = QHBoxLayout(vertice1)
        vertice1layout.addWidget(self.X1)
        vertice1layout.addWidget(self.Y1)
        layout.addWidget(vertice1, 2, 1)
        layout.addWidget(vertice1_button, 2, 2)

        layout.addWidget(self.vertice2label, 3, 0)
        vertice2 = QWidget()
        vertice2layout = QHBoxLayout(vertice2)
        vertice2layout.addWidget(self.X2)
        vertice2layout.addWidget(self.Y2)
        layout.addWidget(vertice2, 3, 1)
        layout.addWidget(vertice2_button, 3, 2)

        apply_btn = QPushButton('Create Wall', self)
        apply_btn.clicked.connect(self.create_wall)

        layout.addWidget(apply_btn, 4, 0)
        self.setLayout(layout)
        self.setGeometry(300, 300, 350, 300)
        vertical_spacer = QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding)
        layout.addItem(vertical_spacer)

    def create_wall(self):
        shielding = self.shielding_input.currentText()
        vertices = [[self.X1.value(), self.Y1.value()], [self.X2.value(), self.Y2.value()]]

        wall_dict = {
            Wall._ShieldingKey: shielding,
            Wall._VerticesKey: vertices
        }
        new_wall = Wall(wall_dict, self.layout.Shieldings)
        self.layout.Walls.append(new_wall)
        self.done.emit()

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


class ScaleEditWidget(QDialog):
    def __init__(self, parentlayout, parent=None):
        super(ScaleEditWidget, self).__init__(parent)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        self.pixellength = 0
        self.current_focus = 1
        self.layout = parentlayout
        self.position_label = QLabel("Determine the start point and end point of the measuring stick, "
                                     "then give the length in centimetres. "
                                     "Note: The program takes the longest vertical or horizontal line into account, but not diagonals.")
        self.position_label.setWordWrap(True)
        self.SelectMode = QCheckBox("Use free selection")
        self.SelectMode.clicked.connect(self.toggleFreeselection)
        self.length = QLabel("Length in centimetres")
        self.length_input = QSpinBox()
        self.length_input.setRange(0, MAX_VALUE)
        self.length_input.valueChanged.connect(self.value_change)
        self.X1 = QSpinBox()
        self.X1.setRange(-MAX_VALUE, MAX_VALUE)
        self.X1.valueChanged.connect(self.value_change)
        self.X2 = QSpinBox()
        self.X2.setRange(-MAX_VALUE, MAX_VALUE)
        self.X2.valueChanged.connect(self.value_change)
        self.Y1 = QSpinBox()
        self.Y1.setRange(-MAX_VALUE, MAX_VALUE)
        self.Y1.valueChanged.connect(self.value_change)
        self.Y2 = QSpinBox()
        self.Y2.setRange(-MAX_VALUE, MAX_VALUE)
        self.Y2.valueChanged.connect(self.value_change)
        vertice1_button = QPushButton("Select point 1 on map")
        vertice2_button = QPushButton("Select point 2 on map")
        vertice1_button.clicked.connect(lambda: self.set_focus(1))
        vertice2_button.clicked.connect(lambda: self.set_focus(2))

        self.scale_label = QLabel("Pixelsize (cm/pixel)")
        self.scale_input = QLineEdit()
        self.scale_input.setText(str(self.layout.pixelsize_cm))
        self.scale_input.setEnabled(False)
        self.scale_input_button = QCheckBox("I know the precise pixelsize value (Advanced)")
        self.scale_input_button.clicked.connect(self.toggle_scale_input)

        layout = QGridLayout()
        layout.setSpacing(2)

        layout.addWidget(self.position_label, 1, 0)
        layout.addWidget(self.length, 2, 0)
        layout.addWidget(self.length_input, 2, 1)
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

        layout.addWidget(self.scale_label, 5, 0)
        layout.addWidget(self.scale_input, 5, 1)
        layout.addWidget(self.scale_input_button, 6, 0)
        layout.addWidget(self.SelectMode, 6, 1)

        edit_btn = QPushButton('Confirm pixelsize', self)
        edit_btn.clicked.connect(self.edit_pixelsize)
        edit_btn.clicked.connect(self.triggerShowlayout.emit)

        layout.addWidget(edit_btn, 7, 0)
        self.setLayout(layout)
        self.setGeometry(300, 300, 350, 300)

    def value_change(self):
        delta_x = abs(self.X1.value() - self.X2.value())
        delta_y = abs(self.Y1.value() - self.Y2.value())
        if self.editPixelSizeCheck:
            if self.freeselection:
                c = delta_x^2 + delta_y^2
                self.pixellength = math.sqrt(c)
                self.PreviewCoords.emit([[self.X1.value(), self.Y1.value()], [self.X2.value(), self.Y2.value()]])
            else:
                if delta_x >= delta_y:
                    self.pixellength = delta_x / self.layout.pixelsize_cm
                    self.PreviewCoords.emit([[self.X1.value(), self.Y1.value()], [self.X2.value(), self.Y1.value()]])
                if delta_y > delta_x:
                    self.pixellength = delta_y / self.layout.pixelsize_cm
                    self.PreviewCoords.emit([[self.X1.value(), self.Y1.value()], [self.X1.value(), self.Y2.value()]])

            if self.length_input.value() > 0 and self.pixellength != 0:
                pixelsize = self.length_input.value() / self.pixellength
                self.scale_input.setText(str(pixelsize))\

    def toggleFreeselection(self):
        self.freeselection ^= True

    def edit_pixelsize(self):
        self.layout.pixelsize_cm = float(self.scale_input.text())
        self.close()
        self.editPixelSizeCheck = False

    def toggle_scale_input(self):
        self.scale_input.setEnabled(self.scale_input_button.isChecked())

    def set_focus(self, focus):
        self.current_focus = focus

    @pyqtSlot(list)
    def set_position(self, coords):
        if self.current_focus == 1:
            self.X1.setValue(coords[0])
            self.Y1.setValue(coords[1])
            self.set_focus(2)
        if self.current_focus == 2:
            self.X2.setValue(coords[0])
            self.Y2.setValue(coords[1])
            self.set_focus(1)
