from pyrateshield.model import Model

from pyrateshield.model_sequences import ModelItemSequence

from pyrateshield import labels
from PyQt5.QtWidgets import QApplication

from PyQt5.QtWidgets import (QWidget, QCheckBox, QPushButton, QVBoxLayout, 
                             QLineEdit, QSpinBox, QGridLayout, QLabel, 
                             QComboBox, QDoubleSpinBox, QColorDialog, 
                             QRadioButton, QScrollBar, QMainWindow)
                             
from PyQt5 import QtCore, QtGui
from PyQt5.QtCore import pyqtSignal
import qtawesome as qta
from pyrateshield import labels, Observable, GLOBAL_LOG_LEVEL
from pyrateshield.gui import io
from pyrateshield.constants import CONSTANTS



MAX_VALUE = float('inf')
MAX_INT_VALUE = 99999999

def safe_get_value_from_widget(widget):
    if isinstance(widget, (EditValueWidget, QDoubleSpinBox, QSpinBox)):
        value = widget.value()
    elif isinstance(widget, QCheckBox):
        value = widget.isChecked()
    elif isinstance(widget, QComboBox):
        value = widget.currentText()
    elif isinstance(widget, (QLineEdit, QLabel)):
         value = widget.text()
    else:
        raise TypeError(type(widget))
    return value

def safe_to_int(value):
    if value == '':
        value = 0
    else:
        value = int(round(float(value)))
    return value

def safe_to_float(value):
    if value == '':
        value = 0
    else:
        value = float(value)
    return value

def safe_set_value_to_widget(widget, value):
    # Set widget to a specified value
    # do not set when value equals current value
    # will not generate events when changed
    
    if isinstance(widget, QSpinBox):
        if widget.value() != safe_to_int(value):
            widget.setValue(safe_to_int(value))
    elif isinstance(widget, QDoubleSpinBox):
        if widget.value() != safe_to_float(value):
            widget.setValue(safe_to_float(value))
    elif isinstance(widget, (QLineEdit, QLabel)):
        if widget.text() != str(value):
            widget.setText(str(value))
    elif isinstance(widget, QCheckBox):
        if widget.isChecked() != value:
            widget.setChecked(value)
    elif isinstance(widget, QScrollBar):
        if widget.value() != safe_to_int(value):
            widget.setValue(safe_to_int(value))
    elif isinstance(widget, QComboBox):
        if value is None:
            value = ''
        if isinstance(value, str):
            value = widget.findText(str(value))        
        if widget.currentIndex != safe_to_int(value):
            widget.setCurrentIndex(safe_to_int(value))
    elif isinstance(widget, EditValueWidget):
        widget.setValue(value)
            
    else:
        raise TypeError(f'Unsupported widget type {type(widget)}')
        
        
class QDoubleSpinBoxInfinite(QDoubleSpinBox):

    def __init__(self, *args, **kwargs):
        super(QDoubleSpinBox, self).__init__(*args, **kwargs)

        self.setMinimum(float('-inf'))
        self.setMaximum(float('inf'))

    def keyPressEvent(self, e: QtGui.QKeyEvent):
        if e.key() == QtCore.Qt.Key_End:
            self.setValue(self.maximum())
        elif e.key() == QtCore.Qt.Key_Home:
            self.setValue(self.minimum())
        else:
            super(QDoubleSpinBox, self).keyPressEvent(e)

class EditValueWidget(QWidget):
    valueChanged = pyqtSignal(object)
    def __init__(self, parent=None):
        print('init')
        QWidget.__init__(self, parent)
        self.layout = QGridLayout()
        self.create_widgets()
        self.create_layout()
        self.set_callbacks()
        self.setLayout(self.layout)
        
    def create_widgets(self):
        pass
    
    def set_callbacks(self):
        pass
    
    def value_changed(self):
        self.valueChanged.emit(self.value())
        
    def create_layout(self):
        pass
    
    def value(self):
        pass
    
    def setValue(self):
        pass
    

    
class PositionWidget(EditValueWidget):
    _position_x_text = "X [cm]:"
    _position_y_text = "Y [cm]:"
        
    def set_callbacks(self):          
        self.x.valueChanged.connect(self.value_changed)
        self.y.valueChanged.connect(self.value_changed)
    
    def value_changed(self, _=None):
        self.valueChanged.emit(self.value())
        
    def create_widgets(self):
        x = QDoubleSpinBox(decimals=1)
        x.setRange(-MAX_VALUE, MAX_VALUE)
    
        y = QDoubleSpinBox(decimals=1)
        y.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.x = x
        self.y = y
        self.position_label = QLabel(labels.POSITION)
        self.position_label.setStyleSheet('font-weight: bold')
        self.position_x_label = QLabel(self._position_x_text)
        self.position_y_label = QLabel(self._position_y_text)
        
    def setValue(self, value):
        safe_set_value_to_widget(self.x, value[0])
        safe_set_value_to_widget(self.y, value[1])
        
    def value(self):
        return [self.x.value(), self.y.value()]
    
    def create_layout(self):
        self.layout.addWidget(self.position_label, 0, 0, 1, 2)

        self.layout.addWidget(self.position_x_label, 1, 0)
        self.layout.addWidget(self.x, 1, 1)
     
        self.layout.addWidget(self.position_y_label, 2, 0)
        self.layout.addWidget(self.y, 2, 1)
        # row += 1
        # self.layout.addWidget(self.position_button, row, 0, 1, 2)
        
    def clear(self):
        self.x.clear()
        self.y.clear()


class VerticesWidget(EditValueWidget):
    _position_x1_text = "X1 [cm]:"
    _position_y1_text = "Y2 [cm]:"
    _position_x2_text = "X1 [cm]:"
    _position_y2_text = "Y2 [cm]:"
        
    def set_callbacks(self):          
        self.x1.valueChanged.connect(self.value_changed)
        self.y1.valueChanged.connect(self.value_changed)
        self.x2.valueChanged.connect(self.value_changed)
        self.y2.valueChanged.connect(self.value_changed)
    
    def value_changed(self, _=None):
        self.valueChanged.emit(self.value())
        
    def create_widgets(self):
        self.x1 = QDoubleSpinBox(decimals=1)
        self.x1.setRange(-MAX_VALUE, MAX_VALUE)
    
        self.y1 = QDoubleSpinBox(decimals=1)
        self.y1.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.x2 = QDoubleSpinBox(decimals=1)
        self.x2.setRange(-MAX_VALUE, MAX_VALUE)
    
        self.y2 = QDoubleSpinBox(decimals=1)
        self.y2.setRange(-MAX_VALUE, MAX_VALUE)
        
        
        self.label = QLabel(labels.VERTICES)
        self.label.setStyleSheet('font-weight: bold')
        
        self.position_x1_label = QLabel(self._position_x1_text)
        self.position_y1_label = QLabel(self._position_y1_text)
        self.position_x2_label = QLabel(self._position_x2_text)
        self.position_y2_label = QLabel(self._position_y2_text)
        
    def setValue(self, value):
        safe_set_value_to_widget(self.x1, value[0][0])
        safe_set_value_to_widget(self.y1, value[0][1])
        safe_set_value_to_widget(self.x2, value[1][0])
        safe_set_value_to_widget(self.y2, value[1][1])
        
    def value(self):
        return [[self.x1.value(), self.y1.value()],
                [self.x2.value(), self.y2.value()]]
    
    def create_layout(self):
        self.layout.addWidget(self.label, 0, 0, 1, 2)

        self.layout.addWidget(self.position_x1_label, 1, 0)
        self.layout.addWidget(self.x1, 1, 1)
     
        self.layout.addWidget(self.position_y1_label, 2, 0)
        self.layout.addWidget(self.y1, 2, 1)
        
        self.layout.addWidget(self.position_x2_label, 3, 0)
        self.layout.addWidget(self.x2, 3, 1)
     
        self.layout.addWidget(self.position_y2_label, 4, 0)
        self.layout.addWidget(self.y2, 4, 1)
        # row += 1
        # self.layout.addWidget(self.position_button, row, 0, 1, 2)
        
    def clear(self):
        self.x.clear()
        self.y.clear()
        
     
class IsotopeWidget(EditValueWidget):
  
    def create_layout(self):        
        self.layout.addWidget(self.isotope_label, 0, 0)
        self.layout.addWidget(self.isotope_input, 0, 1)
        self.layout.addWidget(self.halflife_label, 1, 0)
        self.layout.addWidget(self.halflife_value, 1, 1)
    
        
    def create_widgets(self):
        self.isotope_input = QComboBox()
        self.isotope_input.addItems(CONSTANTS.get_isotope_name_list())
        self.isotope_label = QLabel(labels.ISOTOPE)
        self.halflife_label = QLabel(labels.HALF_LIFE)
        self.halflife_value = QLabel('empty')
        
    def set_callbacks(self):
        callback = self.value_changed
        self.isotope_input.currentTextChanged.connect(callback)
    
    def value_changed(self):
    
        isotope = CONSTANTS.get_isotope_by_name(self.value())
     
        safe_set_value_to_widget(self.halflife_value, isotope.half_life)
        self.valueChanged.emit(self.value())
        
    def value(self):
        return self.isotope_input.currentText()
    
    def setValue(self, value):
        self.isotope_input.setCurrentText(value)       
        



class SelfShieldingWidget(EditValueWidget):
    def create_widgets(self):    
        self.self_shielding_list = QComboBox()
        self.self_shielding_list.addItems(CONSTANTS.self_shielding_options)
        self.self_shielding_label = QLabel(labels.SELF_SHIELDING)
        self.self_shielding_factor_label = QLabel(labels.SELF_SHIELDING_FACTOR)
        self.self_shielding_factor_input = QDoubleSpinBox()
        self.self_shielding_factor_input.setSingleStep(0.01)
        self.self_shielding_factor_input.setRange(0, MAX_VALUE)
        self.self_shielding_factor_input.setDecimals(2)
        self.self_shielding_factor_input.setValue(1.0)     
    
    def create_layout(self):
        self.layout = QGridLayout()
        self.layout.addWidget(self.self_shielding_label, 0, 0)
        self.layout.addWidget(self.self_shielding_list, 0, 1)
        self.layout.addWidget(self.self_shielding_factor_label, 1, 0)
        self.layout.addWidget(self.self_shielding_factor_input, 1, 1)
        
    def set_callbacks(self):
       
        callback = self.value_changed
        
        self.self_shielding_list.currentTextChanged.connect(callback)        
        self.self_shielding_factor_input.valueChanged.connect(callback)
        
    def value_changed(self):
        self.valueChanged.emit(self.value())
        if isinstance(self.value(), str):
            enabled = False
        else:
            enabled = True
            
        self.self_shielding_factor_label.setEnabled(enabled)
        self.self_shielding_factor_input.setEnabled(enabled)
        
        
    def value(self):
        list_value = self.self_shielding_list.currentText()
        if list_value == labels.SELF_SHIELDING_FACTOR:
            return self.self_shielding_factor_input.value()
        else:
            return list_value
        
    def setValue(self, value):
        if not isinstance(value, str):
            self.self_shielding_list.setCurrentText(labels.SELF_SHIELDING_FACTOR)
        else:
            self.self_shielding_list.setCurrentText(value)
            
class MaterialsWidget(EditValueWidget):
    def create_widgets(self):
        self.material1_label = QLabel(labels.MATERIAL + ' 1')
        self.material1_list = QComboBox()
    
        self.thickness1_label = QLabel(labels.THICKNESS)
        self.thickness1_input = QDoubleSpinBox(decimals=3)
    
        self.material2_label = QLabel(labels.MATERIAL + ' 2')
        self.material2_list = QComboBox()
        
        self.thickness2_label = QLabel(labels.THICKNESS)
        self.thickness2_input = QDoubleSpinBox(decimals=3)
    
    def create_layout(self):
        row = 0
        self.layout.addWidget(self.material1_label, row, 0)
        self.layout.addWidget(self.material1_list, row, 1)
        row += 1
        self.layout.addWidget(self.thickness1_label, row, 0)
        self.layout.addWidget(self.thickness1_input, row, 1)
        row += 1
        self.layout.addWidget(self.material2_label, row, 0)
        self.layout.addWidget(self.material2_list, row, 1)
        row += 1
        self.layout.addWidget(self.thickness2_label, row, 0)
        self.layout.addWidget(self.thickness2_input, row, 1)
        
    def set_callbacks(self):
        
        callback = self.value_changed
        
        self.material1_list.currentTextChanged.connect(callback)
        self.material2_list.currentTextChanged.connect(callback)
        self.thickness1_input.valueChanged.connect(callback)
        self.thickness2_input.valueChanged.connect(callback)
    
    def value(self):
        materials1 = safe_get_value_from_widget(self.material1_list)
        thickness1 = safe_get_value_from_widget(self.thickness1_input)
        thickness2 = safe_get_value_from_widget(self.thickness2_input)
        materials2 = safe_get_value_from_widget(self.material2_list)
        
        if thickness1 == 0:
            materials1 = None
        if thickness2 == 0:
            materials2 = None
                    
        return [[materials1, thickness1], [materials2, thickness2]]
    
    def setValue(self, value):
        print(value)
        materials1 = value[0][0]
        thickness1 = value[0][1]
        
        if len(value) == 2:
            materials2 = value[1][0]
            thickness2 = value[1][1]
        else:
            materials2 = None
            thickness2 = 0
            
             
        print(materials1, thickness1, materials2, thickness2)
        
        safe_set_value_to_widget(self.material1_list, materials1)
        safe_set_value_to_widget(self.thickness1_input, thickness1)
        
        
        
        if len(value) == 2:
            
            safe_set_value_to_widget(self.material2_list, materials2)
            safe_set_value_to_widget(self.thickness2_input, thickness2 )
        else:
            safe_set_value_to_widget(self.material2_list, '')
            safe_set_value_to_widget(self.thickness2_input, 0)
    
            
class ModelItemsWidget(EditValueWidget):
    _name_text = "Name:"
    _value_widgets = None
    enabled = None
    name_input = None
    list = None
    valueChanged = pyqtSignal(str, object)
    
    def add_list(self):
        self.list = QComboBox()
        row = self.layout.rowCount()
        self.layout.addWidget(self.list, row, 0, 1, 2)
        
    def add_enabled(self):
        self.enabled = QCheckBox('Enabled')
        row = self.layout.rowCount()
        self.layout.addWidget(self.enabled, row, 0, 1, 2)
    
    def add_name(self):
        self.name_label = QLabel(self._name_text)
        self.name_input = QLineEdit()
        
        row = self.layout.rowCount()
        
        self.layout.addWidget(self.name_label, row, 0)
        self.layout.addWidget(self.name_input, row, 1)
        
    def value_widgets(self):
        if self._value_widgets is None:
            self._value_widgets = {}
            if self.enabled is not None:
                self._value_widgets[labels.ENABLED] = self.enabled
            if self.name_input is not None:
                self._value_widgets[labels.NAME] = self.name_input
        return self._value_widgets
    
    def value_changed(self, label):        
        if label == labels.ENABLED:
            self.set_enabled()
        self.valueChanged.emit(label, self.value(label))
        
    def value(self, label):
        widget = self.value_widgets()[label]
        value = safe_get_value_from_widget(widget)
        return value
    
    def setValue(self, label, value):
        widget = self.value_widgets()[label]
        safe_set_value_to_widget(widget, value)
    
    def values(self):
        return {label: safe_get_value_from_widget(widget)\
                for label, widget in self.value_widgets()}
            
    def setValues(self, values):
        for label, value in values.items():
            print(label, '1', value)
            widget = self.value_widgets()[label]
            print(widget)
            print(type(widget))
            safe_set_value_to_widget(widget, value)
            
        
    def set_callbacks(self):
        if self.enabled is not None:
            callback = lambda _, label=labels.ENABLED: self.value_changed(label)
            self.enabled.stateChanged.connect(callback)
        if self.name_input is not None:
            callback = lambda label=labels.NAME: self.value_changed(label)
            self.name_input.returnPressed.connect(callback)
            
    def set_enabled(self, _=None):
        if self.enabled is not None:
            print('set')
            enabled = self.value(labels.ENABLED)
            
            for item in self.children():
                if not isinstance(item, QWidget):
                    continue
                elif item is self.enabled:
                    print('skip enabled')
                    continue
                elif item is self.list:
                    continue
                else:
                    print(item is enabled)
                    item.setEnabled(enabled)
            

class EditSourcesNMView(ModelItemsWidget):
    LABEL = labels.SOURCES_NM
    explanation = ("To add a new source select Source NM from the toolbar and "
                   "click on the floorplan to add a source at that position."
                   "\n\n"
                   "When setting self shielding to 'Body', pyshield will "
                   "assume 10 cm of water as additional shielding (buildup "
                   "and attenuation). Radtracer will use a pre-simulated "
                   "spectrum after additional 10 cm of "
                   "shielding with water. Note that large differences in results "
                   "may occur between pyshield and radtracer when setting self "
                   "shielding to 'Body.'\n\n"
                   "Note that setting the self shielding to 'Body' may increase "
                   "the dose rates for pyshield for some isotopes. This is due "
                   "to the buildup in 10 cm of water. Using a user defined fixed "
                   "factor could provide a better results for pyshield.")
    
    
    
                
    def create_widgets(self):
        
        super().create_widgets()
        self.position = PositionWidget()
        
        self.isotope = IsotopeWidget()
        
        self.duration = QDoubleSpinBox()
        self.duration.setRange(0, MAX_VALUE)
        self.duration_label = QLabel(labels.DURATION)
        
               
        self.activity = QDoubleSpinBox(decimals=2)
        self.activity.setRange(0, MAX_VALUE)
        self.activity_label = QLabel(labels.ACTIVITY)

        self.number_of_exams_label = QLabel(labels.NUMBER_OF_EXAMS)
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_INT_VALUE)
        

        self.decay_correction = QCheckBox(labels.APPLY_DECAY_CORRECTION)
        
        self.self_shielding = SelfShieldingWidget()
        
        self.clearance_label = QLabel('Clearance Model')
        self.clearance_list = QComboBox()
        
    def value_widgets(self):
       if self._value_widgets is None:
           self._value_widgets = super().value_widgets()
           self._value_widgets[labels.POSITION] = self.position
           self._value_widgets[labels.DURATION] = self.duration
           self._value_widgets[labels.ACTIVITY] = self.activity
           self._value_widgets[labels.ISOTOPE] = self.isotope
           self._value_widgets[labels.SELF_SHIELDING] = self.self_shielding
           self._value_widgets[labels.NUMBER_OF_EXAMS] = self.number_of_exams_input
           self._value_widgets[labels.APPLY_DECAY_CORRECTION] = self.decay_correction
           self._value_widgets[labels.CLEARANCE] = self.clearance_list
       return self._value_widgets
    
    
            

    def create_layout(self):
        
        self.add_list()
        self.add_name()

        row = self.layout.rowCount()
        
        self.layout.addWidget(self.position, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.isotope, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.decay_correction, row, 0, 1, 2)
        
        
        
        row += 1
        
        self.layout.addWidget(self.number_of_exams_label, row, 0)
        self.layout.addWidget(self.number_of_exams_input, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.activity_label, row, 0)
        self.layout.addWidget(self.activity, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.duration_label, row, 0)
        self.layout.addWidget(self.duration, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.self_shielding, row, 0, 1, 2)
        
        
        row += 1

        self.layout.addWidget(self.clearance_label, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.clearance_list, row, 0, 1, 2)
        
        
           
        self.add_enabled()
           
    
    
    def set_callbacks(self):
        super().set_callbacks()
        
        
        label = labels.POSITION
        callback = lambda _, label=label: self.value_changed(label)        
        self.position.valueChanged.connect(callback)
        
        label = labels.ISOTOPE
        callback = lambda _, label=label: self.value_changed(label)        
        self.isotope.valueChanged.connect(callback)
        
        label = labels.APPLY_DECAY_CORRECTION
        callback = lambda _, label=label: self.value_changed(label)        
        self.decay_correction.stateChanged.connect(callback)
        
        label = labels.NUMBER_OF_EXAMS
        callback = lambda _, label=label: self.value_changed(label)
        self.number_of_exams_input.valueChanged.connect(callback)
        
        label = labels.ACTIVITY
        callback = lambda _, label=label: self.value_changed(label)
        self.activity.valueChanged.connect(callback)
        
        label = labels.DURATION
        callback = lambda _, label=label: self.value_changed(label)        
        self.duration.valueChanged.connect(callback)
        
        label = labels.CLEARANCE
        callback = lambda _, label=label: self.value_changed(label)        
        self.clearance_list.currentIndexChanged.connect(callback)
        
        label = labels.CLEARANCE
        callback = lambda _, label=label: self.value_changed(label)        
        self.clearance_list.currentIndexChanged.connect(callback)
        
    
         
class EditClearanceView(ModelItemsWidget):
    explanation = ("\nUp to two biological fraction can be defined with a"
                   " corresponding biological halflife. For each fraction "
                   "pyrateshield will calculate an effective halflife by "
                   "combining the physical halflife and biological halflife. "
                   "If (physical) decay is not checked in the Sources NM tab "
                   "physical decay will be ignored and only biological "
                   "decay will be applied.\n\n"
                   "If the fractions add up to less than 1, no biological"
                   "decay correction will be applied to the remaining fraction"
                   "\n\n"
                   "Optionally fractions can be split in time. The first "
                   "fraction will be integrated until the split time. The "
                   "second fraction and if applicable the remaining fraction "
                   "will be integrated from the split time. Integration will "
                   "always stop after source duration.")
    
    def create_widgets(self):
        super().create_widgets()
        self.add_list()
        self.add_name()
        
        self.decay_fraction1_checkbox = QCheckBox(labels.DECAY_FRACTION1)
        self.decay_fraction1 = QDoubleSpinBox(decimals=2)
        self.decay_fraction1.setRange(0, 1)
        self.decay_fraction1.setSingleStep(0.05)
        

        self.decay_fraction2_checkbox = QCheckBox(labels.DECAY_FRACTION2)
        self.decay_fraction2 = QDoubleSpinBox(decimals=2)
        self.decay_fraction2.setRange(0, 1)
        self.decay_fraction2.setSingleStep(0.05)
        
        # Prevent halflives to become zero
        self.half_life_label1 = QLabel(labels.HALF_LIFE)
        self.half_life_value1 = QDoubleSpinBoxInfinite(decimals=2)
        self.half_life_value1.setRange(0.01, MAX_VALUE)
        
        self.half_life_label2 = QLabel(labels.HALF_LIFE)
        self.half_life_value2 = QDoubleSpinBoxInfinite(decimals=2)
        self.half_life_value2.setRange(0.01, MAX_VALUE)
        
        self.split_time_checkbox = QCheckBox(labels.ENABLE_SPLIT_FRACTIONS)
        self.split_time_label = QLabel(labels.SPLIT_FRACTION_TIME)
        self.split_time_input = QDoubleSpinBox(decimals=1)
        self.split_time_input.setRange(0, MAX_VALUE)
        
        
        
        self.new_button = QPushButton('Add', self)
        self.delete_button = QPushButton("Delete")
        
    def value_widgets(self):
        if self._value_widgets is None:
            self._value_widgets = super().value_widgets()
            self._value_widgets[labels.APPLY_FRACTION1] = self.decay_fraction1_checkbox
            self._value_widgets[labels.APPLY_FRACTION2] = self.decay_fraction2_checkbox
            self._value_widgets[labels.DECAY_FRACTION1] = self.decay_fraction1
            self._value_widgets[labels.DECAY_FRACTION2] = self.decay_fraction2
            self._value_widgets[labels.HALFLIFE1] = self.half_life_value1
            self._value_widgets[labels.HALFLIFE2] = self.half_life_value2
            self._value_widgets[labels.ENABLE_SPLIT_FRACTIONS] = self.split_time_checkbox
            self._value_widgets[labels.SPLIT_FRACTION_TIME] = self.split_time_input
        return self._value_widgets
            
    def value_changed(self, label):
        super().value_changed(label)
        self.set_enabled()
        
    def set_enabled(self):
        enabled = self.list.currentText() != labels.EMPTY_CLEARANCE
            
        for item in self.children():
            if isinstance(item, QWidget):
                if item in (self.list, self.new_button):
                    continue                
                item.setEnabled(enabled)
                
        if not enabled: return

        self.decay_fraction1_checkbox.setChecked(True)
        self.decay_fraction1_checkbox.setEnabled(False)
        
        self.decay_fraction1.setEnabled(True)
        self.half_life_value1.setEnabled(True)
        self.half_life_label1.setEnabled(True)
        
        
        enabled = self.decay_fraction2_checkbox.isChecked()
        print(enabled)
        self.decay_fraction2.setEnabled(enabled)
        self.half_life_value2.setEnabled(enabled)
        self.half_life_label2.setEnabled(enabled)
        
        
        enabled = self.split_time_checkbox.isChecked()
        self.split_time_input.setEnabled(enabled)
        self.split_time_label.setEnabled(enabled)
        
        if enabled:
            self.decay_fraction1_checkbox.setChecked(True)
            self.decay_fraction1.setEnabled(False)
            self.half_life_value1.setEnabled(True)
            
            self.decay_fraction2_checkbox.setChecked(True)
            self.decay_fraction2_checkbox.setEnabled(False)
            self.decay_fraction2.setEnabled(False)
            self.half_life_value2.setEnabled(True)
        else:
            self.decay_fraction2_checkbox.setEnabled(True)
        
       
            
        
        
     
    def setEnabled(self, enabled):

        
        
        if enabled:
            print('Yes')
            self.set_enabled()
        
                    
        
    
    
    def set_callbacks(self):
        super().set_callbacks()
        label = labels.HALFLIFE1
        callback = lambda _, label=label: self.value_changed(label)        
        self.half_life_value1.valueChanged.connect(callback)
        
        label = labels.HALFLIFE2
        callback = lambda _, label=label: self.value_changed(label)        
        self.half_life_value2.valueChanged.connect(callback)

        label = labels.SPLIT_FRACTION_TIME
        callback = lambda _, label=label: self.value_changed(label)        
        self.split_time_input.valueChanged.connect(callback)
        
        label = labels.DECAY_FRACTION1
        callback = lambda _, label=label: self.value_changed(label)        
        self.decay_fraction1.valueChanged.connect(callback)
        
        
        
        label = labels.DECAY_FRACTION2
        callback = lambda _, label=label: self.value_changed(label)        
        self.decay_fraction1.valueChanged.connect(callback)
        
        label = labels.APPLY_FRACTION1
        callback = lambda _, label=label: self.value_changed(label)        
        self.decay_fraction1_checkbox.stateChanged.connect(callback)
        
        label = labels.APPLY_FRACTION2
        callback = lambda _, label=label: self.value_changed(label)        
        self.decay_fraction2_checkbox.stateChanged.connect(callback)
        
        label = labels.ENABLE_SPLIT_FRACTIONS
        callback = lambda _, label=label: self.value_changed(label)        
        self.split_time_checkbox.stateChanged.connect(callback)
    
    def create_layout(self):
        super().create_layout()
        
        row = self.layout.rowCount() + 1
     
        self.layout.addWidget(self.decay_fraction1_checkbox, row, 0)
        self.layout.addWidget(self.decay_fraction1, row, 1)
        row += 1
        self.layout.addWidget(self.half_life_label1, row, 0)
        self.layout.addWidget(self.half_life_value1, row, 1)    
                
        row += 1
        
        self.layout.addWidget(self.decay_fraction2_checkbox, row, 0)
        self.layout.addWidget(self.decay_fraction2, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.half_life_label2, row, 0)
        self.layout.addWidget(self.half_life_value2, row, 1)  
        
       
        row += 1
        
        self.layout.addWidget(self.split_time_checkbox, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.split_time_label, row, 0)
        self.layout.addWidget(self.split_time_input, row, 1)
   
        row += 1
        
        self.layout.addWidget(self.new_button, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.delete_button, row, 0, 1, 2)
        
        
   
    

class EditModelItemsController():
    def __init__(self, model=None, view=None):
        self.model = model
        print(self.model)
        self.view = view
        self.connect_model()
        self.set_callbacks()

    
    def set_callbacks(self):
        if self.view.list is not None:
            self.view.list.currentIndexChanged.connect(self.list_selection)
        self.view.valueChanged.connect(self.value_changed)
        
    def value_changed(self, label, value):        
        self.item_in_view().update_by_dict({label: value})
    
    def list_selection(self, index):
        print(index)
        self.item_to_view(self.model.itemAtIndex(index))
        
    def item_in_view(self):
        return self.model.itemByName(self.view.list.currentText())
        
    def item_to_view(self, item):
        self.view.setValues(item.to_dict())
        if hasattr(item, 'enabled'):
            self.view.set_enabled()
             
    def connect_model(self):
        if self.view.list is not None:
            self.view.list.setModel(self.model)
        
        self.model.dataChanged.connect(self.update)
        
    def update(self, index, _):
        item = self.model.itemAtIndex(index)
        self.item_to_view(item)


class EditSourcesNMController(EditModelItemsController):
    def clearances(self):
        return self.model.parent().clearances
    
    def connect_model(self, model):
        super().connect_model(model)
        self.view.clearance_list.setModel(self.clearances())
        
class EditWallsController(EditModelItemsController):
    def shieldings(self):
        return self.model.parent().shieldings
    
    def item_in_view(self):
        index = self.view.scroll_widget.sliderPosition()
        return self.model.itemAtIndex(index)
    
    def set_callbacks(self):
        super().set_callbacks()
        self.view.scroll_widget.valueChanged.connect(self.list_selection)
    def connect_model(self):
        super().connect_model()
        self.view.shielding_list.setModel(self.shieldings())
         

class EditSourcesXrayView(ModelItemsWidget):
 
    explanation = ("To add a new source select Source Xray from the toolbar and "
                   "click on the floorplan to add a source at that position.")
                   
    
    @property
    def kvp_labels(self):
        return [str(item.kvp) for item in CONSTANTS.xray]
    
    def create_widgets(self):
        super().create_widgets()
        self.add_list()
        self.add_name()
        
        self.position = PositionWidget()
        
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_INT_VALUE)
        self.number_of_exams_label = QLabel(labels.NUMBER_OF_EXAMS)
        
        self.kvp = QComboBox()
        self.kvp.addItems(self.kvp_labels) 
        self.kvp_label = QLabel(labels.KVP)

        self.dap = QDoubleSpinBox()
        self.dap.setRange(0, MAX_VALUE)
        self.dap_label = QLabel(labels.DAP)
        
    def value_widgets(self):
        if self._value_widgets is None:
            self._value_widgets = super().value_widgets()
            self._value_widgets[labels.POSITION] = self.position
            self._value_widgets[labels.NUMBER_OF_EXAMS] = self.number_of_exams_input
            self._value_widgets[labels.KVP] = self.kvp
            self._value_widgets[labels.DAP] = self.dap
        return self._value_widgets
        
    def set_callbacks(self):
        super().set_callbacks()
        label = labels.POSITION
        callback = lambda _, label=label: self.value_changed(label)        
        self.position.valueChanged.connect(callback)
        
        
        label = labels.NUMBER_OF_EXAMS
        callback = lambda _, label=label: self.value_changed(label)        
        self.number_of_exams_input.valueChanged.connect(callback)
        
        label = labels.KVP
        callback = lambda _, label=label: self.value_changed(label)        
        self.kvp.currentTextChanged.connect(callback)
        
        label = labels.DAP
        callback = lambda _, label=label: self.value_changed(label)        
        self.dap.valueChanged.connect(callback)

    def create_layout(self):
        
        row = self.layout.rowCount() + 1
        self.layout.addWidget(self.number_of_exams_label, row, 0)
        self.layout.addWidget(self.number_of_exams_input, row, 1)
        
        row += 1
        self.layout.addWidget(self.kvp_label, row, 0)
        self.layout.addWidget(self.kvp, row, 1)
        row += 1
        self.layout.addWidget(self.dap_label, row, 0)
        self.layout.addWidget(self.dap, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.position, row, 0, 1, 2)
        
        self.add_enabled()
        
class EditSourcesCTView(ModelItemsWidget):
  
    explanation = ("To add a new source select Source CT from the toolbar and "
                   "click on the floorplan to add a source at that position.")
   
    
    @property
    def kvp_labels(self):
        return [str(item.kvp) for item in CONSTANTS.ct]
    
    def create_widgets(self):
        super().create_widgets()
        self.add_list()
        self.add_name()
        self.position = PositionWidget()
        
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_INT_VALUE)
        self.number_of_exams_label = QLabel(labels.NUMBER_OF_EXAMS)

        self.kvp = QComboBox()
        self.kvp.addItems(self.kvp_labels) 
        self.kvp_label = QLabel(labels.KVP)

        self.body_part = QComboBox()
        self.body_part.addItems(CONSTANTS.CT_body_part_options ) 
        self.body_part_label = QLabel(labels.CT_BODY_PART)

        self.dlp = QDoubleSpinBox()
        self.dlp.setRange(0, MAX_VALUE)
        self.dlp_label = QLabel(labels.DLP)
        
    def value_widgets(self):
        if self._value_widgets is None:
            self._value_widgets = super().value_widgets()
            self._value_widgets[labels.POSITION] = self.position
            self._value_widgets[labels.NUMBER_OF_EXAMS] = self.number_of_exams_input
            self._value_widgets[labels.KVP] = self.kvp
            self._value_widgets[labels.CT_BODY_PART] = self.body_part
            self._value_widgets[labels.DLP] = self.dlp
        return self._value_widgets

        
    def set_callbacks(self):
        super().set_callbacks()
        
        label = labels.POSITION
        callback = lambda _, label=label: self.value_changed(label)        
        self.position.valueChanged.connect(callback)
        
        
        label = labels.NUMBER_OF_EXAMS
        callback = lambda _, label=label: self.value_changed(label)                
        self.number_of_exams_input.valueChanged.connect(callback)
        
        label = labels.KVP
        callback = lambda _, label=label: self.value_changed(label)        
        self.kvp.currentTextChanged.connect(callback)
 
        
        label = labels.DLP
        callback = lambda _, label=label: self.value_changed(label)        
        self.dlp.valueChanged.connect(callback)
                
        label = labels.CT_BODY_PART
        callback = lambda _, label=label: self.value_changed(label)        
        self.body_part.currentTextChanged.connect(callback)
        
        
    def create_layout(self):
        row = self.layout.rowCount() + 1
        self.layout.addWidget(self.number_of_exams_label, row, 0)
        self.layout.addWidget(self.number_of_exams_input, row, 1)
        row += 1
        self.layout.addWidget(self.kvp_label, row, 0)
        self.layout.addWidget(self.kvp, row, 1)
        row += 1
        self.layout.addWidget(self.body_part_label, row, 0)
        self.layout.addWidget(self.body_part, row, 1)
        row += 1
        self.layout.addWidget(self.dlp_label, row, 0)
        self.layout.addWidget(self.dlp, row, 1)
        row += 1 
        self.layout.addWidget(self.position, row, 0, 1, 2)
        
        self.add_enabled()


    
        
class EditShieldingView(ModelItemsWidget):
    
    _color = 'r'
    _DEFAULT_THICKNESS = 1
    _DEFAULT_LINEWIDTH = 1
    
   
    def create_widgets(self):
        super().create_widgets()
        self.add_list()
        self.add_name()
        #icon = qta.icon('fa5s.circle', color='red')
        self.color_button = QPushButton("Select Color", self)
        #self.color_button.setIcon(icon)

        
        self.materials = MaterialsWidget()
        # materials = [material.name for material in CONSTANTS.materials]
        
        # self.material1_list.addItems(materials)
        # self.material2_list.addItems(materials)

       
        
        self.line_width_label = QLabel(labels.LINEWIDTH)
        self.line_width = QDoubleSpinBox()
        
        
        self.new_button = QPushButton('Add', self)
        self.delete_button = QPushButton("Delete")
        

        
    def value_widgets(self):
        if self._value_widgets is None:
            self._value_widgets = super().value_widgets()
            self._value_widgets[labels.MATERIALS] = self.materials
            self._value_widgets[labels.LINEWIDTH] = self.line_width
        return self._value_widgets
    
    def value(self, label):
        if label == labels.COLOR:
            return self._color
        else:
            return super().value(label)
        
    def value_changed(self, label):
        print(label)
        super().value_changed(label)
        
    def values(self, label):
        values = super().values()
        values[labels.COLOR] = self._color
        
    def setValue(self, label, value):
        if label == labels.COLOR:
            self.setColor(value)
        else:
            super().setValue(label, value)
            
    def setValues(self, values):
        if labels.COLOR in values.keys():
            self.setColor(values.pop(labels.COLOR))
        super().setValues(values)
    
    def create_layout(self):
        
        row = self.layout.rowCount() + 1
        
        self.layout.addWidget(self.materials, row, 0, 1, 2)
        
        
        
        row += 1
        self.layout.addWidget(self.line_width_label, row, 0)
        self.layout.addWidget(self.line_width, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.color_button, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.new_button, row, 0)
        self.layout.addWidget(self.delete_button, row, 1)
        
    def set_callbacks(self):
        super().set_callbacks()                
        
        label = labels.MATERIALS
        callback = lambda _, label=label: self.value_changed(label)        
        self.materials.valueChanged.connect(callback)
        
        
         
        label = labels.LINEWIDTH
        callback = lambda _, label=label: self.value_changed(label)  
        self.line_width.valueChanged.connect(callback)
        
        self.color_button.clicked.connect(self.select_color)
        
        
    def color(self):       
        return self._color
    
    def setColor(self, color):
        self._color = color        
        icon = qta.icon('fa5s.circle', color=color)
        
        self.color_button.setIcon(icon)
        
        self.value_changed(labels.COLOR)
    
    
    def select_color(self):
        color = QColorDialog().getColor()
        if color.isValid():
            self.setColor(color.name())
     

class EditShieldingsController(EditModelItemsController):
    def connect_model(self):
        
        super().connect_model()
        print('set model')
        materials = self.model.parent().materials
        self.view.materials.material1_list.setModel(materials)
        self.view.materials.material2_list.setModel(materials)
        self.model.nameChanged.connect(self.name_changed)
        
    def name_changed(self, old_name, new_name):
        print('data changed', old_name, new_name)
       

class EditWallsView(ModelItemsWidget):
    explanation = ("To add a Wall select Wall from the toolbar. "
                   "Click and hold the left mouse button to draw a wall")
    
    start_x1, start_y1, start_x2, start_y2 = ['X1 [cm]', 'Y1 [cm]', 
                                              'X2 [cm]', 'Y2 [cm]']
    
    def create_widgets(self):
        super().create_widgets()
        
        self.shielding_label = QLabel("Shielding")
        self.shielding_list = QComboBox()
        
        self.vertices = VerticesWidget()
                                
        self.scroll_widget = QScrollBar(QtCore.Qt.Horizontal)
        self.scroll_widget.setPageStep(1)
        
        self.index_label = QLabel()
    
    
        
    def value_widgets(self):
        if self._value_widgets is None:
            self._value_widgets = super().value_widgets()
            self._value_widgets[labels.SHIELDING] = self.shielding_list
            self._value_widgets[labels.VERTICES] = self.vertices
        return self._value_widgets
        
    def set_callbacks(self):
        label = labels.SHIELDING
        callback = lambda _, label=label: self.value_changed(label)
        self.shielding_list.currentTextChanged.connect(callback)
        
        
        label = labels.VERTICES
        callback = lambda _, label=label: self.value_changed(label)
        self.vertices.valueChanged.connect(callback)
                
        
    def setIndex(self, index=None):
        if index is None:
            return
        
        self.scroll_widget.setValue(index)
        self.index_label.setText(f'Wall index {index}')
        
    def create_layout(self): 
        row = 0
        
        self.layout.addWidget(self.scroll_widget, row , 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.index_label, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.shielding_label, row, 0)
        self.layout.addWidget(self.shielding_list, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.vertices, row, 0, 1, 2)
        
            
       
    
    
                
      
                    
                    
                    



        
if __name__ == "__main__":
    from pyrateshield import model_items
    x=Model.load_from_project_file('../example_projects/SmallProject/project.zip')   
    sequence = x.sources_nm
    sequence.rowsRemoved.connect(print)
    sequence.dataChanged.connect(print)
    #sequence.deleteItem(sequence.items[0])
    sequence.items[0].name='test'
    
    x.sources_xray.addItem(model_items.SourceXray())
    x.sources_xray.addItem(model_items.SourceXray())
    app = QApplication([])
    window = QMainWindow()
    widget = EditShieldingView()
    window.setCentralWidget(widget)
    
    #contr = EditShieldingsController(model=x.walls, view=widget)
    contr = EditShieldingsController(model=x.shieldings, view=widget)
    window.show()    
    app.exec_()


        

    # def disconnect_model(self):
    #     super().disconnect_model()
    #     self.model.clearances.disconnect(self)
        
    # def update_clearance_name(self, event_data=None):
    #     model_item, label, old_value, value = event_data
    #     if label == labels.NAME:
    #         self.update_clearance_list()
    
    # def update_clearance_list(self, event_data=None):
    #     self.logger.debug('Updating clearance list')
        
    #     item = self.get_item_in_view()
        
    #     if item is None:
    #         current_clearance = None
    #     else:
    #         current_clearance = item.clearance
        
    #     self.view.clearance_list.clear()
        
    #     for item in self.model.clearances:
    #         self.view.clearance_list.addItem(item.name)

    #     if current_clearance is not None:
    #         safe_set_value_to_widget(self.view.clearance_list, 
    #                                  current_clearance)
            
            
            
            