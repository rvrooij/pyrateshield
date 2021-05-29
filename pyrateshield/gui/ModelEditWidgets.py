import math

from PyQt5 import QtCore
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from pyrateshield.gui.models import Nuclear, CT, Xray, CriticalPoint, Wall, Shielding

import abc
import copy

MAX_VALUE = 999999999


class GeneralSource(QWidget):
    def __init__(self, parent=None):
        super(GeneralSource, self).__init__()

        self.name = QLineEdit()

        self.X = QSpinBox()
        self.Y = QSpinBox()
        self.X.setRange(-MAX_VALUE, MAX_VALUE)
        self.Y.setRange(-MAX_VALUE, MAX_VALUE)
        self.X.clear()
        self.Y.clear()

        self.grid = QGridLayout()
        self.grid.setSpacing(5)

        self.grid.addWidget(QLabel("Name"), 0, 0)
        self.grid.addWidget(self.name, 0, 1, 1, 2)

        self.grid.addWidget(QLabel("Position [cm]"), 1, 0)
        self.grid.addWidget(self.X, 1, 1)
        self.grid.addWidget(self.Y, 1, 2)

        self.setLayout(self.grid)

    def get_position(self):
        return [self.X.value(), self.Y.value()]

    @pyqtSlot(list)
    def set_position(self, coords):
        self.X.setValue(coords[0])
        self.Y.setValue(coords[1])

    @abc.abstractmethod
    def set_values(self, source):
        pass

    @abc.abstractmethod
    def get_source_object(self):
        pass


class NuclearSourceWidget(GeneralSource):
    def __init__(self, isotopes, parent=None):
        super(NuclearSourceWidget, self).__init__(self)

        self.isotopes = isotopes

        selfshielding_options = []
        for isotope in self.isotopes.values():
            selfshielding_options.extend(isotope.SelfShieldingOptions)
        selfshielding_options = sorted(list(set(selfshielding_options)))

        self.exposure_duration = QDoubleSpinBox()
        self.exposure_duration.setRange(0, MAX_VALUE)

        self.activity = QSpinBox()
        self.activity.setRange(0, MAX_VALUE)

        self.isotope_input = QComboBox()
        self.isotope_input.addItems(self.isotopes.keys())
        self.isotope_input.currentIndexChanged.connect(self.on_selection)

        self.selfshielding_input = QComboBox()
        self.selfshielding_input.addItems(selfshielding_options)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, MAX_VALUE)
        self.quantity_input.clear()

        self.decay_correction = QCheckBox(Nuclear._DecayCorrectionKey)
        self.decay_correction.stateChanged.connect(self.on_selection)
        self.isotope_halflife_label = QLabel("")
        self.isotope_halflife_value = QLineEdit("")
        self.isotope_halflife_value.setReadOnly(True)

        self.biological_decay = QCheckBox(Nuclear._ApplyBiologicalDecayKey)
        self.biological_decay.stateChanged.connect(self.on_selection)

        self.biological_halflife_label = QLabel("Half-life [hours]")
        self.biological_halflife_value = QDoubleSpinBox()
        self.biological_halflife_value.setRange(-MAX_VALUE, MAX_VALUE)

        row = 2
        self.grid.addWidget(QLabel(Nuclear._QuantityKey), row, 0)
        self.grid.addWidget(self.quantity_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(Nuclear._ActivityKey), row, 0)
        self.grid.addWidget(self.activity, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(Nuclear._IsotopeKey), row, 0)
        self.grid.addWidget(self.isotope_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(Nuclear._SelfShieldingKey), row, 0)
        self.grid.addWidget(self.selfshielding_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(Nuclear._DurationKey), row, 0)
        self.grid.addWidget(self.exposure_duration, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(self.decay_correction, row, 0)
        self.grid.addWidget(self.isotope_halflife_label, row, 1)
        self.grid.addWidget(self.isotope_halflife_value, row, 2)
        row += 1
        self.grid.addWidget(self.biological_decay, row, 0)
        self.grid.addWidget(self.biological_halflife_label, row, 1)
        self.grid.addWidget(self.biological_halflife_value, row, 2)

    def clear_values(self):
        self.name.clear()
        self.quantity_input.clear()
        self.activity.clear()
        self.isotope_input.setCurrentIndex(0)
        self.selfshielding_input.setCurrentIndex(0)
        self.exposure_duration.clear()
        self.decay_correction.setChecked(True)
        self.biological_decay.setChecked(False)
        self.biological_halflife_value.setValue(24)
        self.X.clear()
        self.Y.clear()

    def set_values(self, source):
        self.name.setText(source.Name)
        self.quantity_input.setValue(source.Quantity)
        self.activity.setValue(source.Activity)
        self.isotope_input.setCurrentIndex(self.isotope_input.findText(source.Isotope.Name))
        self.selfshielding_input.setCurrentIndex(self.selfshielding_input.findText(source.SelfShielding))
        self.exposure_duration.setValue(source.Duration)
        self.decay_correction.setChecked(source.ApplyDecayCorrection)
        self.biological_decay.setChecked(source.ApplyBiologicalDecay)
        self.biological_halflife_value.setValue(source.BiologicalHalflifeHours)
        self.X.setValue(source.Position[0])
        self.Y.setValue(source.Position[1])

    def get_source_object(self):
        dct = {
            Nuclear._NameKey: self.name.text(),
            Nuclear._DurationKey: self.exposure_duration.value(),
            Nuclear._ActivityKey: self.activity.value(),
            Nuclear._IsotopeKey: self.isotope_input.currentText(),
            Nuclear._SelfShieldingKey: self.selfshielding_input.currentText(),
            Nuclear._QuantityKey: self.quantity_input.value(),
            Nuclear._DecayCorrectionKey: self.decay_correction.isChecked(),
            Nuclear._ApplyBiologicalDecayKey: self.biological_decay.isChecked(),
            Nuclear._BiologicalHalflifeHoursKey: self.biological_halflife_value.value(),
            Nuclear._PositionKey: self.get_position()
        }
        return Nuclear(dct, self.isotopes)

    def on_selection(self):
        """
        Callback when selection is made: ensure states of all widgets are consistent
        """
        isotope = self.isotopes.get(self.isotope_input.currentText(), None)

        if isotope is None: # Not sure if this can occur
            self.isotope_halflife_label.setText("")
            self.isotope_halflife_value.setText("")
            self.selfshielding_input.setCurrentIndex(-1)
        else:
            self.isotope_halflife_label.setText(f"Half-life [{isotope.Halflife_units}]")
            self.isotope_halflife_value.setText(str(isotope.Halflife_value))

            for i in range(self.selfshielding_input.count()):
                # Enable/disable self shielding options for this isotope
                enabled = self.selfshielding_input.itemText(i) in isotope.SelfShieldingOptions
                self.selfshielding_input.model().item(i).setEnabled(enabled)

            if self.selfshielding_input.currentText() not in isotope.SelfShieldingOptions:
                # The current self-shielding is not available for the newly selected
                # isotope. Automatically select an alternative option.
                self.selfshielding_input.setCurrentText(isotope.SelfShieldingOptions[0])

        self.isotope_halflife_label.setEnabled(self.decay_correction.isChecked())
        self.isotope_halflife_value.setEnabled(self.decay_correction.isChecked())

        self.biological_decay.setEnabled(self.decay_correction.isChecked())
        self.biological_halflife_label.setEnabled(self.biological_decay.isChecked() and self.decay_correction.isChecked())
        self.biological_halflife_value.setEnabled(self.biological_decay.isChecked() and self.decay_correction.isChecked())


class CTSourceWidget(GeneralSource):
    def __init__(self, parent=None):
        super(CTSourceWidget, self).__init__(self)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, MAX_VALUE)
        self.quantity_input.clear()

        self.kVp = QComboBox()
        self.kVp.addItems(['120', '140']) #FIXME: these should be defined in Constants

        self.BodyPart = QComboBox()
        self.BodyPart.addItems(["Body", "Head"])

        self.DLP = QDoubleSpinBox()
        self.DLP.setRange(0, MAX_VALUE)

        row = 2
        self.grid.addWidget(QLabel(CT._QuantityKey), row, 0)
        self.grid.addWidget(self.quantity_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(CT._kVpKey), row, 0)
        self.grid.addWidget(self.kVp, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(CT._BodyPartKey), row, 0)
        self.grid.addWidget(self.BodyPart, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(CT._DLPKey), row, 0)
        self.grid.addWidget(self.DLP, row, 1, 1, 2)

    def clear_values(self):
        self.name.clear()
        self.X.clear()
        self.Y.clear()
        self.quantity_input.clear()
        self.kVp.setCurrentIndex(0)
        self.BodyPart.setCurrentIndex(0)
        self.DLP.clear()

    def set_values(self, source):
        self.name.setText(source.Name)
        self.X.setValue(source.Position[0])
        self.Y.setValue(source.Position[1])
        self.quantity_input.setValue(source.Quantity)
        self.kVp.setCurrentIndex(self.kVp.findText(str(int(source.kVp))))
        self.BodyPart.setCurrentIndex(self.BodyPart.findText(source.BodyPart))
        self.DLP.setValue(source.DLP)

    def get_source_object(self):
        dct = {
            CT._NameKey: self.name.text(),
            CT._PositionKey: self.get_position(),
            CT._QuantityKey: self.quantity_input.value(),
            CT._kVpKey: int(self.kVp.currentText()),
            CT._BodyPartKey: self.BodyPart.currentText(),
            CT._DLPKey: self.DLP.value(),
        }
        return CT(dct)


class XraySourceWidget(GeneralSource):
    def __init__(self, parent=None):
        super(XraySourceWidget, self).__init__(self)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, MAX_VALUE)
        self.quantity_input.clear()

        self.kVp = QComboBox()
        self.kVp.addItems(['30', '50', '70', '100', '125', '150']) #FIXME: these should be defined in Constants

        self.DAP = QDoubleSpinBox()
        self.DAP.setRange(0, MAX_VALUE)

        row = 2
        self.grid.addWidget(QLabel(Xray._QuantityKey), row, 0)
        self.grid.addWidget(self.quantity_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(Xray._kVpKey), row, 0)
        self.grid.addWidget(self.kVp, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(Xray._DAPKey), row, 0)
        self.grid.addWidget(self.DAP, row, 1, 1, 2)

    def clear_values(self):
        self.name.clear()
        self.X.clear()
        self.Y.clear()
        self.quantity_input.clear()
        self.kVp.setCurrentIndex(0)
        self.DAP.clear()

    def set_values(self, source):
        self.name.setText(source.Name)
        self.X.setValue(source.Position[0])
        self.Y.setValue(source.Position[1])
        self.quantity_input.setValue(source.Quantity)
        self.kVp.setCurrentIndex(self.kVp.findText(str(int(source.kVp))))
        self.DAP.setValue(source.DAP)

    def get_source_object(self):
        dct = {
            Xray._NameKey: self.name.text(),
            Xray._PositionKey: self.get_position(),
            Xray._QuantityKey: self.quantity_input.value(),
            Xray._kVpKey: int(self.kVp.currentText()),
            Xray._DAPKey: self.DAP.value(),
        }
        return Xray(dct)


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


class SourceCreationWidget(QWidget):
    done = pyqtSignal()

    def __init__(self, model_layout, sourcetype, parent=None):
        super(SourceCreationWidget, self).__init__(parent)

        self.model_layout = model_layout

        if sourcetype == "NM":
            self.source_widget = NuclearSourceWidget(model_layout.Isotopes)
        elif sourcetype == "CT":
            self.source_widget = CTSourceWidget()
        elif sourcetype == "Xray":
            self.source_widget = XraySourceWidget()

        self.source_widget.clear_values()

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
        self.model_layout.Sources.append(new_source)
        self.done.emit()
        self.source_widget.clear_values()

    def cancelBtn_callback(self):
        self.source_widget.clear_values()


class SourceManager(QWidget):
    state_changed = pyqtSignal()

    def __init__(self, model_layout, coords_signal, parent):
        super(SourceManager, self).__init__()

        self.parent = parent
        self.model_layout = model_layout
        self.coords_signal = coords_signal

        self.source_list = QListWidget()
        self.update_source_list()

        editBtn = QPushButton("Edit", self)
        duplicateBtn = QPushButton("Duplicate", self)
        deleteBtn = QPushButton("Delete", self)

        editBtn.clicked.connect(self.editBtn_callback)
        duplicateBtn.clicked.connect(self.duplicateBtn_callback)
        deleteBtn.clicked.connect(self.deleteBtn_callback)

        hbox = QHBoxLayout()
        hbox.addWidget(editBtn)
        hbox.addWidget(duplicateBtn)
        hbox.addWidget(deleteBtn)
        vbox = QVBoxLayout()
        vbox.addWidget(self.source_list)
        vbox.addLayout(hbox)
        self.setLayout(vbox)

    def update(self):
        self.update_source_list()
        self.state_changed.emit()

    def update_source_list(self):
        self.source_list.clear()
        for i, source in enumerate(self.model_layout.Sources):
            self.source_list.addItem(f"{i+1}: {source.Name}")

    def editBtn_callback(self):
        index = self.source_list.currentRow()
        if index >= 0:
            source = self.model_layout.Sources[index]

            window = SourceEditWidget(self.model_layout, source, parent=self.parent)
            self.coords_signal.connect(window.source_widget.set_position)
            window.finished.connect(window.deleteLater)
            window.finished.connect(self.update)
            window.show()

    def duplicateBtn_callback(self):
        index = self.source_list.currentRow()
        if index >= 0:
            new_source = copy.copy( self.model_layout.Sources[index] )
            self.model_layout.Sources.insert(index+1, new_source)
            self.update()

    def deleteBtn_callback(self):
        index = self.source_list.currentRow()
        if index >= 0:
            del self.model_layout.Sources[index]
            self.update()


class ShieldingEditWidget(QDialog):
    def __init__(self, parentlayout, index, shielding, parent=None):
        super(ShieldingEditWidget, self).__init__(parent)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        self.layout = parentlayout
        self.index = index
        self.shielding = shielding

        self.clrPicker = QPushButton("Open color dialog", self)
        self.clrPicker.clicked.connect(self.on_click)

        colorBox = QLineEdit()
        self.ColorBox = colorBox
        self.ColorBox.setText(shielding.Color)

        self.cb_label = QLabel("Material 1")
        self.cb_input = QComboBox()
        materials = self.layout.BaseMaterials.keys()
        self.cb_input.addItems(materials)
        self.cb_input.setCurrentText(shielding.Materials[0][0].Name)

        self.mat_1_label = QLabel("Material 1 thickness (cm)")
        self.mat_1_input = QDoubleSpinBox()
        self.mat_1_input.setValue(shielding.Materials[0][1])

        self.cb_2_label = QLabel("Material 2")
        self.cb_2_input = QComboBox()
        self.cb_2_input.addItem('')
        self.cb_2_input.addItems(materials)
        if len(shielding.Materials) > 1:
            self.cb_2_input.setCurrentText(shielding.Materials[1][0].Name)

        self.mat_2_label = QLabel("Material 2 thickness (cm)")
        self.mat_2_input = QDoubleSpinBox()
        if len(shielding.Materials) > 1:
            self.mat_2_input.setValue(shielding.Materials[1][1])

        self.lineWidth_label = QLabel("Line width (mm)")
        self.lineWidth = QDoubleSpinBox()
        self.lineWidth.setValue(shielding.Linewidth)

        self.edit = QPushButton("Edit")
        self.edit.clicked.connect(self.edit_shielding)
        self.delete = QPushButton("Delete")
        self.delete.clicked.connect(self.delete_shielding)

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
        layout.addWidget(self.edit, 6, 0)
        layout.addWidget(self.delete, 6, 1)

        self.setLayout(layout)
        self.setGeometry(300, 300, 350, 300)

    @pyqtSlot()
    def on_click(self):
        self.openColorDialog()

    def openColorDialog(self):
        color = QColorDialog.getColor()

        if color.isValid():
            self.ColorBox.setText(color.name())

    def delete_shielding(self):
        del self.layout.Shieldings[self.index]
        self.close()

    def edit_shielding(self):
        shieldingName = self.cb_input.currentText() + str(self.mat_1_input.value())
        mat_1 = self.cb_input.currentText()
        mat_1_width = self.mat_1_input.value()
        mat_2 = self.cb_2_input.currentText()
        mat_2_width = self.mat_2_input.value()
        shieldingColor = self.ColorBox.text()
        line_width = self.lineWidth.value()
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

        materials = self.layout.BaseMaterials
        new_shielding = Shielding(shielding_dict, materials)
        self.layout.Shieldings[self.index] = new_shielding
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
        self.updateShieldings()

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

    def updateShieldings(self):
        self.shielding_input.clear()
        for key, shielding in self.layout.Shieldings.items():
            self.shielding_input.addItem(shielding.Name)

        for key, shielding in self.layout.Shieldings.items():
            pixmap = QPixmap(100, 100)
            pixmap.fill(QColor(shielding.Color))
            icon = QIcon(pixmap)
            self.shielding_input.setItemIcon(self.shielding_input.findText(shielding.Name), icon)

        self.shielding_input.setCurrentIndex(-1)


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
    PreviewCoords = QtCore.pyqtSignal(list)
    freeselection = False
    triggerShowlayout = QtCore.pyqtSignal()
    editPixelSizeCheck = False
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
