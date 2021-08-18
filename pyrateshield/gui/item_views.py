from PyQt5.Qt import Qt
from PyQt5.QtWidgets import (QWidget, QCheckBox, QListWidget, QPushButton, 
QHBoxLayout, QVBoxLayout, QLineEdit, QSpinBox, QGridLayout, QLabel, QComboBox, 
QDoubleSpinBox, QSpacerItem, QSizePolicy, QDialog, QColorDialog)
from PyQt5.QtCore import pyqtSlot
from pyrateshield import labels
from pyrateshield.model_items import Constants
from PyQt5.QtCore import pyqtSignal

MAX_VALUE = 999999999
CONSTANTS = Constants()


class EditItemBase(QWidget):
    _layout = None
    new_item_selected = pyqtSignal()
    
    _position_x_text = "Position X:"
    _position_y_text = "Position Y:"
    _name_text = "Name:"

    
    def __init__(self, parent=None):
        super(QWidget, self).__init__(parent)
        self.create_widgets()
        self.create_layout()
        self.setLayout(self.layout)
        
    @property
    def layout(self):
        if self._layout is None:
            self._layout = QGridLayout()
        return self._layout
    
    def create_widgets(self):
        self.list = QComboBox(self)
        self.save_button = QPushButton('Save', self)
        
        self.undo_button = QPushButton('Undo', self)
        
        self.new_button = QPushButton('New', self)
        self.delete_button = QPushButton('Delete', self)
        
        x = QSpinBox()
        x.setRange(-MAX_VALUE, MAX_VALUE)
        y = QSpinBox()
        y.setRange(-MAX_VALUE, MAX_VALUE)
        self.X = x
        self.Y = y
        self.position_x_label = QLabel(self._position_x_text)
        self.position_y_label = QLabel(self._position_y_text)
        
        self.name_label = QLabel(self._name_text)
        self.name_input = QLineEdit()
        

    def create_layout(self):
        
        self.layout.addWidget(self.list, 0 , 0, 1, 2)
        self.layout.addWidget(self.new_button, 1, 0)
        self.layout.addWidget(self.delete_button, 1, 1)
        self.layout.addWidget(self.undo_button, 2, 0)
        self.layout.addWidget(self.save_button, 2, 1)
        
        self.layout.addWidget(self.name_label, 3, 0)
        self.layout.addWidget(self.name_input, 3, 1)
        
        self.layout.addWidget(self.position_x_label, 4, 0)
        self.layout.addWidget(self.X, 4, 1)
        
        self.layout.addWidget(self.position_y_label, 5, 0)
        self.layout.addWidget(self.Y, 5, 1)
        
    def clear(self):
        self.X.clear()
        self.Y.clear()
        self.name_input.clear()
        
        
class EditWallsView(EditItemBase):
    _position_x_text = "Start X:"
    _position_y_text = "Start Y:"
    _position_x2_text = "End X:"
    _position_y2_text = "End Y:"
    
    def __init__(self, parent=None):
        super(EditWallsView, self).__init__(parent)



    def create_widgets(self):
        super().create_widgets()
        self.shielding_label = QLabel("Choose shielding")
        self.shielding_input = QComboBox()
        self.name_input.setReadOnly(True)
        
        
        self.X2 = QSpinBox()
        self.X2.setRange(-MAX_VALUE, MAX_VALUE)

        self.Y2 = QSpinBox()
        self.Y2.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.position_x2_label = QLabel(self._position_x2_text)
        self.position_y2_label = QLabel(self._position_y2_text)
        
    def create_layout(self):
        super().create_layout()
        row = self.layout.rowCount() + 1
        self.layout.addWidget(self.position_x2_label, row, 0)
        self.layout.addWidget(self.X2, row, 1)
 
        row += 1
        
        self.layout.addWidget(self.position_y2_label, row, 0)
        self.layout.addWidget(self.Y2, row, 1)
        
        row += 1

        self.layout.addWidget(self.shielding_label, row, 0)
        self.layout.addWidget(self.shielding_input, row, 1)
    
    def clear(self):
        super().clear()
        self.X2.clear()
        self.Y2.clear()
        

        
class EditSourcesNMView(EditItemBase):

    def create_widgets(self):
        super().create_widgets()
    
        self.duration = QDoubleSpinBox()
        self.duration.setRange(0, MAX_VALUE)
        
        self.activity = QSpinBox()
        self.activity.setRange(0, MAX_VALUE)
        
        self.isotope_input = QComboBox()
        self.isotope_input.addItems(CONSTANTS.isotopes.isotope_names)
        
        self.self_shielding_input = QComboBox()
        self.self_shielding_input.addItems(CONSTANTS.isotopes[0].self_shielding_options)
        
        
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_VALUE)
        

        self.decay_correction = QCheckBox(labels.APPLY_DECAY_CORRECTION)
        
        self.isotope_halflife_label = QLabel(labels.HALF_LIFE)
        self.isotope_halflife_value = QLineEdit("")
        self.isotope_halflife_value.setReadOnly(True)

        self.biological_decay = QCheckBox(labels.APPLY_BIOLOGICAL_DECAY)
        self.biological_halflife_label = QLabel(labels.HALF_LIFE)
        
        self.biological_halflife_value = QDoubleSpinBox()
        self.biological_halflife_value.setRange(-MAX_VALUE, MAX_VALUE)
        
        
    def clear(self):
        super().clear()
        self.activity.clear()
        self.number_of_exams_input.clear()
        self.decay_correction.setChecked(False)
        self.isotope_halflife_value.clear()
        self.biological_decay.setChecked(False)
        self.biological_halflife_value.clear()
        self.duration.clear()
        
        
        

    def create_layout(self):
        super().create_layout()

        row = self.layout.rowCount() + 1
        
        self.layout.addWidget(QLabel(labels.NUMBER_OF_EXAMS), row, 0)
        self.layout.addWidget(self.number_of_exams_input, row, 1, 1, 2)
        
        row += 1
        self.layout.addWidget(QLabel(labels.ACTIVITY), row, 0)
        self.layout.addWidget(self.activity, row, 1, 1, 2)
        row += 1
        self.layout.addWidget(QLabel(labels.ISOTOPE), row, 0)
        self.layout.addWidget(self.isotope_input, row, 1)
        row += 1
        self.layout.addWidget(QLabel(labels.SELF_SHIELDING), row, 0)
        self.layout.addWidget(self.self_shielding_input, row, 1)
        row += 1
        self.layout.addWidget(QLabel(labels.DURATION), row, 0)
        self.layout.addWidget(self.duration, row, 1)
        row += 1
        self.layout.addWidget(self.decay_correction, row, 0, 1, 2)
        row += 1
        self.layout.addWidget(self.isotope_halflife_label, row, 0)
        self.layout.addWidget(self.isotope_halflife_value, row, 1)
        row += 1
        self.layout.addWidget(self.biological_decay, row, 0, 1, 2)
        row += 1
        self.layout.addWidget(self.biological_halflife_label, row, 0)
        self.layout.addWidget(self.biological_halflife_value, row, 1)


class EditCriticalPointsView(EditItemBase):

    def create_widgets(self):
        super().create_widgets()
        


        self.occupancy_factor_label = QLabel("Occupancy Factor:")
        self.occupancy_factor_input = QDoubleSpinBox()
        self.occupancy_factor_input.setSingleStep(0.05)
        self.occupancy_factor_input.setRange(0, 1)
        self.occupancy_factor_input.setValue(1)


        
       
        
        self.clear()
        
    
    def clear(self):
        super().clear()
        self.name_input.clear()
        self.occupancy_factor_input.clear()


        
    def create_layout(self):
        super().create_layout() 
        nrows = self.layout.rowCount()
        


        self.layout.addWidget(self.occupancy_factor_label, nrows+2, 0)
        self.layout.addWidget(self.occupancy_factor_input, nrows+2, 1)


        
        
        
        

    @pyqtSlot(list)
    def set_position(self, coords):
        self.X.setValue(coords[0])
        self.Y.setValue(coords[1])              
                   
        
        
       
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

class EditSourceView(QWidget):
    _source_widget = None
    def __init__(self, source_type='NM', parent=None):
        super(EditSourceView, self).__init__(parent)
        self.source_type = source_type
        
        if self.source_type == labels.SOURCES_NM:
            self.source_widget = EditSourcesNMView(self)
        elif self.source_type == labels.SOURCES_CT:
            self.source_widget = EditSourceCTView(self)
        elif self.source_type == labels.SOURCES_XRAY:
            self.source_widget = EditSourceXrayView(self)
        else:
            raise ValueError(f'Unknows source type {source_type}!')
            
            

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
        
class EditSourceViewBase(QWidget):
    def __init__(self, parent):
        super(EditSourceViewBase, self).__init__(parent)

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
        
        
class EditSourceXrayView(EditSourceViewBase):
    def __init__(self, parent=None):
        super(EditSourceXrayView, self).__init__(parent)

        self.number_of_exams = QSpinBox()
        self.number_of_exams.setRange(0, MAX_VALUE)
        self.number_of_exams.clear()

        self.kVp = QComboBox()
        self.kVp.addItems(['30', '50', '70', '100', '125', '150']) #FIXME: these should be defined in Constants

        self.DAP = QDoubleSpinBox()
        self.DAP.setRange(0, MAX_VALUE)

        row = 2
        self.grid.addWidget(QLabel(labels.NUMBER_OF_EXAMS), row, 0)
        self.grid.addWidget(self.number_of_exams, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.KVP), row, 0)
        self.grid.addWidget(self.kVp, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.DAP), row, 0)
        self.grid.addWidget(self.DAP, row, 1, 1, 2)

    def clear_values(self):
        self.name.clear()
        self.X.clear()
        self.Y.clear()
        self.quantity_input.clear()
        self.kVp.setCurrentIndex(0)
        self.DAP.clear()

class EditSourceCTView(EditSourceViewBase):
    def __init__(self, parent=None):
        super(EditSourceCTView, self).__init__(parent)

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
        self.grid.addWidget(QLabel(labels.NUMBER_OF_EXAMS), row, 0)
        self.grid.addWidget(self.quantity_input, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.KVP), row, 0)
        self.grid.addWidget(self.kVp, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.BODY_PART), row, 0)
        self.grid.addWidget(self.BodyPart, row, 1, 1, 2)
        row += 1
        self.grid.addWidget(QLabel(labels.DLP), row, 0)
        self.grid.addWidget(self.DLP, row, 1, 1, 2)

    def clear_values(self):
        self.name.clear()
        self.X.clear()
        self.Y.clear()
        self.quantity_input.clear()
        self.kVp.setCurrentIndex(0)
        self.BodyPart.setCurrentIndex(0)
        self.DLP.clear()


    




        
        
   
class EditPixelSizeView(QDialog):
   
    freeselection = False
    
    editPixelSizeCheck = False
    def __init__(self, parent=None):
        super(EditPixelSizeView, self).__init__(parent)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        
        
        
        self.current_focus = 1
        
        self.position_label = QLabel("Determine the start point and end point of the measuring stick, "
                                     "then give the length in centimetres. "
                                     "Note: The program takes the longest vertical or horizontal line into account, but not diagonals.")
        self.position_label.setWordWrap(True)
        self.SelectMode = QCheckBox("Use free selection")
        
        self.length = QLabel("Length in centimetres")
        self.length_input = QSpinBox()
        self.length_input.setRange(0, MAX_VALUE)
        
        self.X1 = QSpinBox()
        self.X1.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.X2 = QSpinBox()
        self.X2.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.Y1 = QSpinBox()
        self.Y1.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.Y2 = QSpinBox()
        self.Y2.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.vertice1_button = QPushButton("Select point 1 on map")
        self.vertice2_button = QPushButton("Select point 2 on map")
        

        self.scale_label = QLabel("Pixelsize (cm/pixel)")
        self.scale_input = QLineEdit()
        
        self.scale_input.setEnabled(False)
        self.scale_input_button = QCheckBox("I know the precise pixelsize value (Advanced)")
        
        layout = QGridLayout()
        layout.setSpacing(2)

        layout.addWidget(self.position_label, 1, 0)
        layout.addWidget(self.length, 2, 0)
        layout.addWidget(self.length_input, 2, 1)
        layout.addWidget(self.vertice1_button, 3, 0)
        self.vertice1 = QWidget()
        vertice1layout = QHBoxLayout(self.vertice1)
        vertice1layout.addWidget(self.X1)
        vertice1layout.addWidget(self.Y1)
        layout.addWidget(self.vertice1, 3, 1)

        layout.addWidget(self.vertice2_button, 4, 0)
        self.vertice2 = QWidget()
        vertice2layout = QHBoxLayout(self.vertice2)
        vertice2layout.addWidget(self.X2)
        vertice2layout.addWidget(self.Y2)
        layout.addWidget(self.vertice2, 4, 1)

        layout.addWidget(self.scale_label, 5, 0)
        layout.addWidget(self.scale_input, 5, 1)
        layout.addWidget(self.scale_input_button, 6, 0)
        layout.addWidget(self.SelectMode, 6, 1)

        edit_btn = QPushButton('Confirm pixelsize', self)


        layout.addWidget(edit_btn, 7, 0)
        self.setLayout(layout)
        self.setGeometry(300, 300, 350, 300)

    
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



class EditShieldingView(QDialog):
    def __init__(self, parent=None):
        super(EditShieldingView, self).__init__(parent)

        self.setWindowFlag(Qt.WindowStaysOnTopHint)

        
        

        self.clrPicker = QPushButton("Open color dialog", self)
        

        colorBox = QLineEdit()
        self.ColorBox = colorBox
        

        self.cb_label = QLabel("Material 1")
        self.cb_input = QComboBox()

        
        

        self.mat_1_label = QLabel("Material 1 thickness (cm)")
        self.mat_1_input = QDoubleSpinBox()
    
        self.cb_2_label = QLabel("Material 2")
        self.cb_2_input = QComboBox()

        materials = [material.name for material in CONSTANTS.materials]
        self.cb_input.addItems(materials)
        
        self.cb_2_input.addItem('')
        self.cb_2_input.addItems(materials)
        
        self.mat_2_label = QLabel("Material 2 thickness (cm)")
        self.mat_2_input = QDoubleSpinBox()
        

        self.lineWidth_label = QLabel("Line width (mm)")
        self.lineWidth = QDoubleSpinBox()
        

        self.edit = QPushButton("Edit")
        
        self.delete = QPushButton("Delete")
        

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