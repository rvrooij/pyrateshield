from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QWidget, QCheckBox, QListWidget, QPushButton, QHBoxLayout, QVBoxLayout, QLineEdit, QSpinBox, QGridLayout, QLabel, QComboBox, QDoubleSpinBox
from PyQt5.QtCore import pyqtSlot
import abc
from pyrateshield.model_items import Constants
from pyrateshield import labels
from pyrateshield.model_items import SourceNM


MAX_VALUE = 999999999
CONSTANTS = Constants()


class SourceViewBase(QWidget):
    def __init__(self, parent=None):
        super(SourceViewBase, self).__init__()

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


class SourceControllerBase():
    @abc.abstractmethod
    def set_values(self, source):
        pass

    @abc.abstractmethod
    def get_source_object(self):
        pass


class SourceNMController(SourceControllerBase):
    def __init__(self, model, view):
        self.model = model
        self.view = view
    
        
        self.isotope_input.currentIndexChanged.connect(self.on_selection)
        self.decay_correction.stateChanged.connect(self.on_selection)
        self.biological_decay.stateChanged.connect(self.on_selection)

    def on_selection(self):
        """
        Callback when selection is made: ensure states of all widgets are consistent
        """
        isotope = CONSTANTS.isotopes[self.view.isotope_input.currentText()]
        self.view.isotope_halflife_value.setText(str(isotope.half_life))

        for i in range(self.view.selfshielding_input.count()):
            # Enable/disable self shielding options for this isotope
            enabled = self.view.selfshielding_input.itemText(i) in isotope.self_shielding_options
            
            self.view.selfshielding_input.model().item(i).setEnabled(enabled)

            
        self.view.isotope_halflife_label.setEnabled(self.view.decay_correction.isChecked())
        self.view.isotope_halflife_value.setEnabled(self.view.decay_correction.isChecked())

        self.view.biological_decay.setEnabled(self.view.decay_correction.isChecked())
        self.view.biological_halflife_label.setEnabled(self.view.biological_decay.isChecked() and self.view.decay_correction.isChecked())
        self.view.biological_halflife_value.setEnabled(self.view.biological_decay.isChecked() and self.view.decay_correction.isChecked())
        
        
    
    
    def clear_values(self):
        self.view.name.clear()
        self.view.number_of_exams.clear()
        self.view.activity.clear()
        self.view.isotope_input.setCurrentIndex(0)
        self.view.selfshielding_input.setCurrentIndex(0)
        self.view.exposure_duration.clear()
        self.view.decay_correction.setChecked(True)
        self.view.biological_decay.setChecked(False)
        self.view.biological_halflife_value.setValue(24)
        self.view.X.clear()
        self.view.Y.clear()

    def set_values(self, source):
        self.view.name.setText(source.name)
        self.view.number_of_exams.setValue(source.number_of_exams)
        self.view.activity.setValue(source.activity)
        self.view.isotope_input.setCurrentIndex(self.view.isotope_input.findText(source.isotope.name))
        self.view.selfshielding_input.setCurrentIndex(self.view.selfshielding_input.findText(source.self_shielding))
        self.view.exposure_duration.setValue(source.duration)
        self.view.decay_correction.setChecked(source.apply_decay_correction)
        self.view.biological_decay.setChecked(source.apply_biological_decay)
        self.view.biological_halflife_value.setValue(source.biological_halflife_hours)
        self.view.X.setValue(source.position[0])
        self.view.Y.setValue(source.position[1])
        
    def get_source_object(self):

        dct = {
            labels.NAME: self.view.name.text(),
            labels.DURATION: self.view.exposure_duration.value(),
            labels.ACTIVITY: self.view.activity.value(),
            labels.ISOTOPE: self.view.isotope_input.currentText(),
            labels.SELF_SHIELDING: self.view.selfshielding_input.currentText(),
            labels.NUMBER_OF_EXAMS: self.view.quantity_input.value(),
            labels.APPLY_DECAY_CORRECTION: self.view.decay_correction.isChecked(),
            labels.APPLY_BIOLOGICAL_DECAY: self.view.biological_decay.isChecked(),
            labels.BIOLOGICAL_HALFLIFE: self.view.biological_halflife_value.value(),
            labels.POSITION: self.view.get_position()
        }
        return SourceNM.from_dict(dct)
    
    

class SourceNMView(SourceViewBase):
    def __init__(self):
        super(SourceNMView, self).__init__(self)

        self.exposure_duration = QDoubleSpinBox()
        self.exposure_duration.setRange(0, MAX_VALUE)
        
        self.activity = QSpinBox()
        self.activity.setRange(0, MAX_VALUE)
        
        self.isotope_input = QComboBox()
        self.isotope_input.addItems(CONSTANTS.isotopes.isotope_names)
        
        self.selfshielding_input = QComboBox()
        self.selfshielding_input.addItems(CONSTANTS.isotopes[0].self_shielding_options)
        
        
        
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_VALUE)
        self.number_of_exams_input.clear()

        self.decay_correction = QCheckBox(labels.APPLY_DECAY_CORRECTION)
        
        self.isotope_halflife_label = QLabel("")
        self.isotope_halflife_value = QLineEdit("")
        self.isotope_halflife_value.setReadOnly(True)

        self.biological_decay = QCheckBox(labels.APPLY_BIOLOGICAL_DECAY)
        self.biological_halflife_label = QLabel(labels.HALF_LIFE)
        
        self.biological_halflife_value = QDoubleSpinBox()
        self.biological_halflife_value.setRange(-MAX_VALUE, MAX_VALUE)

        row = 2
        self.grid.addWidget(QLabel(labels.NUMBER_OF_EXAMS), row, 0)
        self.grid.addWidget(self.number_of_exams_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.ACTIVITY), row, 0)
        self.grid.addWidget(self.activity, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.ISOTOPE), row, 0)
        self.grid.addWidget(self.isotope_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.SELF_SHIELDING), row, 0)
        self.grid.addWidget(self.selfshielding_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.DURATION), row, 0)
        self.grid.addWidget(self.exposure_duration, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(self.decay_correction, row, 0)
        self.grid.addWidget(self.isotope_halflife_label, row, 1)
        self.grid.addWidget(self.isotope_halflife_value, row, 2)
        row += 1
        self.grid.addWidget(self.biological_decay, row, 0)
        self.grid.addWidget(self.biological_halflife_label, row, 1)
        self.grid.addWidget(self.biological_halflife_value, row, 2)

    
    



class SourceCreationWidgetController:
    done = pyqtSignal()
    def __init__(self, model, sourcetype):
        self.model = model
        self.sourcetype = sourcetype
        
class SourceController():
    def __init__(self):
        self.view.source_widget.clear_values()
        self.view.saveBtn.clicked.connect(self.saveBtn_callback)
        self.view.cancelBtn.clicked.connect(self.cancelBtn_callback)
        self.source_widget.clear_values()
        
    def saveBtn_callback(self):
        raise NotImplementedError()
        new_source = self.view.source_widget.get_source_object()
        self.model_layout.Sources.append(new_source)
        self.done.emit()
        self.source_widget.clear_values()

    def cancelBtn_callback(self):
        self.source_widget.clear_values()
        
        
class SourceView(QWidget):
    _source_widget = None
    def __init__(self, source_type='NM'):
        super(SourceView, self).__init__()
        self.source_type = source_type
        
        if self.source_type == "NM":
            self.source_widget = SourceNMView()
        
        
    

        
    def create_widgets(self):
        self.saveBtn = QPushButton("Save", self)
        self.cancelBtn = QPushButton("Cancel")
        
    def layout_widgets(self):
        hbox = QHBoxLayout()
        hbox.addWidget(self.saveBtn)
        hbox.addWidget(self.cancelBtn)

        vbox = QVBoxLayout()
        vbox.addWidget(self.source_widget)
        vbox.addLayout(hbox)
        self.setLayout(vbox)
        
        


        
            # elif sourcetype == "CT":
                
            #     self.source_widget = CTSourceWidget()
            # elif sourcetype == "Xray":
            #     self.source_widget = XraySourceWidget()

        

        

       


    
        
        

class SourceManagerController():
    state_changed = pyqtSignal()
    def __init__(self, model, view, coords_signal):
        self.model = model
        self.view = view
        self.coords_signal = coords_signal
        
        self.view.duplicateBtn.clicked.connect(self.duplicateBtn_callback)
        self.editBtn.clicked.connect(self.editBtn_callback)
        
        self.deleteBtn.clicked.connect(self.deleteBtn_callback)
        
        self.update_source_list()
        
        
        
    def editBtn_callback(self):
        raise  NotImplementedError()
        # index = self.source_list.currentRow()
        # if index >= 0:
        #     source = self.model_layout.Sources[index]

        #     window = SourceEditWidget(self.model_layout, source, parent=self.parent)
        #     self.coords_signal.connect(window.source_widget.set_position)
        #     window.finished.connect(window.deleteLater)
        #     window.finished.connect(self.update)
        #     window.show()

    def duplicateBtn_callback(self):
        raise NotImplementedError()
        # index = self.source_list.currentRow()
        # if index >= 0:
        #     new_source = copy.copy( self.model_layout.Sources[index] )
        #     self.model_layout.Sources.insert(index+1, new_source)
        #     self.update()

    def deleteBtn_callback(self):
        raise NotImplementedError()
        # index = self.source_list.currentRow()
        # if index >= 0:
        #     del self.model_layout.Sources[index]
        #     self.update()

    def update_source_list(self):
        self.view.source_list.clear()
        for i, source in enumerate(self.model):
            self.view.source_list.addItem(f"{i+1}: {source.Name}")
            
    def update(self):
        self.update_source_list()
        self.state_changed.emit()
        
        
class SourceManagerView(QWidget):
    def __init__(self, parent):
        super(SourceManagerView, self).__init__()
        self.prent = parent
        self.source_list = QListWidget()
        

        self.editBtn = QPushButton("Edit", self)
        self.duplicateBtn = QPushButton("Duplicate", self)
        self.deleteBtn = QPushButton("Delete", self)

        

        hbox = QHBoxLayout()
        hbox.addWidget(self.editBtn)
        hbox.addWidget(self.duplicateBtn)
        hbox.addWidget(self.deleteBtn)
        vbox = QVBoxLayout()
        vbox.addWidget(self.source_list)
        vbox.addLayout(hbox)
        self.setLayout(vbox)

    

    

    

