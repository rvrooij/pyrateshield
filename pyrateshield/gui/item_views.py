from PyQt5.QtWidgets import (QWidget, QCheckBox, QPushButton, QVBoxLayout, 
                             QLineEdit, QSpinBox, QGridLayout, QLabel, 
                             QComboBox, QDoubleSpinBox, QColorDialog, 
                             QRadioButton, QScrollBar)
from PyQt5 import QtCore
import qtawesome as qta
from pyrateshield import labels, Observable
from pyrateshield.constants import Constants

MAX_VALUE = 999999999
CONSTANTS = Constants()

WIDGET_WIDTH = 300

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
    
    if isinstance(widget, (QSpinBox, QDoubleSpinBox)):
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
        if isinstance(value, str):
            value = widget.findText(str(value))
        if widget.currentIndex != safe_to_int(value):
            widget.setCurrentIndex(safe_to_int(value))
    else:
        raise TypeError(f'Unsupported widget type {type(widget)}')
            
    
        
class EditViewBase(QWidget, Observable):
    EVENT_VIEW_UPDATE = 'event_view_update'
    _layout = None
    def __init__(self, parent=None):
        QWidget.__init__(self, parent)
        Observable.__init__(self)
        self.create_widgets()
        self.create_layout()
        self.set_callbacks()
        self.set_stretch()
        
    def set_callbacks(self):
        pass
    
    def create_widgets(self):
        pass
    
    def create_layout(self, label):
        pass
    
    def emit_change(self, event_data=None):
        self.logger.debug(f'View changed with event data: {str(event_data)}')
        self.emit(self.EVENT_VIEW_UPDATE, event_data)
        
    
    def set_stretch(self):
        self.stretch_layout = QVBoxLayout()
        if hasattr(self, 'explanation'):
            label = QLabel(self.explanation)
            label.setWordWrap(True)
            self.stretch_layout.addWidget(label)
            
        self.stretch_layout.addLayout(self.layout)
        self.stretch_layout.addStretch(1)
        self.setLayout(self.stretch_layout)
        
    @property
    def layout(self):
        if self._layout is None:
            self._layout = QGridLayout()
        return self._layout
        
    def set_enabled(self, enabled):
        index = self.layout.count()
        for i in range(index):
            widget = self.layout.itemAt(i).widget()
            widget.setEnabled(enabled)
            
            
        

        
# class LoadSaveView(EditViewBase):
#     explanation = "Loading or a new project will destroy any unsaved changes!"
#     def create_widgets(self):                
#         self.save_project_button = QPushButton("Save Project")
#         self.load_project_button = QPushButton("Load Project")        
        
#     def create_layout(self):
#         row = 0        
#         self.layout.addWidget(self.save_project_button, row, 0, 1, 2)        
#         row += 1        
#         self.layout.addWidget(self.load_project_button, row, 0, 1, 2)        
#         row += 1
#         self.layout.addWidget(self.save_project_button, row, 0, 1, 2)
        
#         self.setFixedWidth(WIDGET_WIDTH)



class EditListViewBase(EditViewBase):
    _name_text = "Name:"
    EVENT_LIST_SELECTION = 'event_list_selection'
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(WIDGET_WIDTH)
        
    def create_widgets(self):
        self.list = QComboBox(self)
        
        # self.save_button = QPushButton('Save', self)
        # self.undo_button = QPushButton('Undo', self)
        #self.new_button = QPushButton('Add', self)
        #self.delete_button = QPushButton('Delete', self)
    
        self.name_label = QLabel(self._name_text)
        self.name_input = QLineEdit()
        
        self.enabled_checkbox = QCheckBox('Enabled')
        
    def set_enabled(self, enabled):
        super().set_enabled(enabled)   
        
        self.list.setEnabled(True)

    def set_callbacks(self):
        label = labels.NAME
        callback = lambda label=label: self.emit_change(label)
        self.name_input.returnPressed.connect(callback)
        
        label = labels.ENABLED
        callback = lambda event_data, labels=label: self.emit_change(label)        
        self.enabled_checkbox.stateChanged.connect(callback)
    
        
        
        self.list.currentIndexChanged.connect(lambda _: self.list_selection())

        
    def list_selection(self):
       
        self.emit(self.EVENT_LIST_SELECTION, event_data=self.list.currentIndex())

        
    def create_layout(self):
        row = 0
        
        self.layout.addWidget(self.list, row , 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.name_label, row, 0)
        self.layout.addWidget(self.name_input, row, 1)
      
        self.create_layout_body()
        
        row  = self.layout.rowCount() + 1

        self.layout.addWidget(self.enabled_checkbox, row, 0)

        
    def create_layout_body(self):
        pass
        
    def clear(self):
        self.name_input.clear()      
    
    def emit_change(self, label):
        self.logger.debug(f'Item {label} in view changed')
        value = self.to_dict()[label]
        super().emit_change(event_data = {label: value})
        
    def to_dict(self):
        return {labels.NAME: self.name_input.text(),
                labels.ENABLED: self.enabled_checkbox.isChecked()}
    
    def from_dict(self, dct):
        #self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
        for label, value in dct.items():
            if label == labels.NAME:
                safe_set_value_to_widget(self.name_input, value)
                self.logger.debug(f'Setting list to {value}')
                safe_set_value_to_widget(self.list, value)
            elif label == labels.ENABLED:
                safe_set_value_to_widget(self.enabled_checkbox, value)
        #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
        
        


        
class EditListViewPositionBase(EditListViewBase):
    _position_x_text = "X [cm]:"
    _position_y_text = "Y [cm]:"
    
    
    def set_callbacks(self):
        super().set_callbacks()
        
        label = labels.POSITION
        callback = lambda _, label=label: self.emit_change(label)
        
        self.x.valueChanged.connect(callback)
        self.y.valueChanged.connect(callback)
        

    def to_dict(self):
        dct = super().to_dict()
        dct[labels.POSITION] = self.get_position()
        return dct

    def from_dict(self, dct):
       super().from_dict(dct)       
       #self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
       for label, value in dct.items():
            if label == labels.POSITION:
                self.set_position(value)
       #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
  
    def create_widgets(self):
        super().create_widgets()

        x = QSpinBox()
        x.setRange(-MAX_VALUE, MAX_VALUE)
        y = QSpinBox()
        y.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.x = x
        self.y = y
        self.position_label = QLabel(labels.POSITION)
        self.position_label.setStyleSheet('font-weight: bold')
        self.position_x_label = QLabel(self._position_x_text)
        self.position_y_label = QLabel(self._position_y_text)
        
        #self.position_button = QPushButton("Set Position By Mouse")
        
    def create_layout_body(self):
        row = self.layout.rowCount() + 1
        self.layout.addWidget(self.position_label, row, 0, 1, 2)
        row += 1
        self.layout.addWidget(self.position_x_label, row, 0)
        self.layout.addWidget(self.x, row, 1)
        row += 1
        self.layout.addWidget(self.position_y_label, row, 0)
        self.layout.addWidget(self.y, row, 1)
        # row += 1
        # self.layout.addWidget(self.position_button, row, 0, 1, 2)
        
    def clear(self):
        super().clear()
        self.x.clear()
        self.y.clear()
        
    def set_position(self, coords):
        safe_set_value_to_widget(self.x, coords[0])
        safe_set_value_to_widget(self.y, coords[1])
        
    def get_position(self):
        return [self.x.value(), self.y.value()]
        

        
        
class EditShieldingView(EditListViewBase):
    _color = 'r'
    _DEFAULT_THICKNESS = 1
    _DEFAULT_LINEWIDTH = 1
    
    def from_dict(self, dct):
        super().from_dict(dct)
       # self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
       # self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
        
        for label, value in dct.items():
            if label == labels.MATERIALS:
                self.set_materials(value)
    
            elif label == labels.COLOR:
                if self.color != value:
                    self.color = value
                
            elif label == labels.LINEWIDTH:
                safe_set_value_to_widget(self.line_width, value)
        #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
        
    
    @property
    def color(self):       
        return self._color
    
    @color.setter
    def color(self, color):
        self._color = color        
        icon = qta.icon('fa5s.circle', color=color)
        
        self.color_button.setIcon(icon)
        
        self.emit_change(labels.COLOR)
    
    
    def select_color(self):
        color = QColorDialog().getColor()
        if color.isValid():
            self.color = color.name()
            
    def to_dict(self):
        dct = super().to_dict()
        dct.pop(labels.ENABLED, None)
        
        dct[labels.LINEWIDTH]   = self.line_width.value()
        dct[labels.COLOR]       = self.color
        dct[labels.MATERIALS]   = self.get_materials()
    
        
        return dct
    
    def get_materials(self):
        material1 = self.material1_list.currentText()
        thickness1 = self.thickness1_input.value()
        
        material2 = self.material2_list.currentText()
        thickness2 =  self.thickness2_input.value()
        
        materials = [[material1, thickness1], [material2, thickness2]]
        return materials
    
    
    def set_materials(self, materials):
        if len(materials) > 0:
             material1, thickness1 = materials[0]
        else:
            material1, thickness1 = [labels.EMPTY_MATERIAL, 0]
            
        if len(materials) > 1:
            material2, thickness2 = materials[1]
        else:
            material2, thickness2 = [labels.EMPTY_MATERIAL, 0]

        safe_set_value_to_widget(self.material1_list, material1)
        safe_set_value_to_widget(self.material2_list, material2)
        safe_set_value_to_widget(self.thickness1_input, thickness1)
        safe_set_value_to_widget(self.thickness2_input, thickness2)

    
    def create_widgets(self):
        super().create_widgets()
        
        #icon = qta.icon('fa5s.circle', color='red')
        self.color_button = QPushButton("Select Color", self)
        #self.color_button.setIcon(icon)

        self.material1_label = QLabel(labels.MATERIAL + ' 1')
        self.material1_list = QComboBox()

    
        self.thickness1_label = QLabel(labels.THICKNESS)
        self.thickness1_input = QDoubleSpinBox(decimals=3)
    
        self.material2_label = QLabel(labels.MATERIAL + ' 2')
        self.material2_list = QComboBox()

        materials = [material.name for material in CONSTANTS.materials]
        
        self.material1_list.addItems(materials)
        self.material2_list.addItems(materials)

        self.thickness2_label = QLabel(labels.THICKNESS)
        self.thickness2_input = QDoubleSpinBox(decimals=3)
        
        self.line_width_label = QLabel(labels.LINEWIDTH)
        self.line_width = QDoubleSpinBox()
        
        self.enabled_checkbox.setVisible(False)
        self.new_button = QPushButton('Add', self)
        self.delete_button = QPushButton("Delete")
        
        
    def set_enabled(self, enabled):
        super().set_enabled(enabled)
        self.new_button.setEnabled(True)
        

    def set_callbacks(self):
        super().set_callbacks()
        
        label = labels.MATERIALS
        callback = lambda _, label=label: self.emit_change(label)
        
        self.material1_list.currentTextChanged.connect(callback)
        self.material2_list.currentTextChanged.connect(callback)
        self.thickness1_input.valueChanged.connect(callback)
        self.thickness2_input.valueChanged.connect(callback)
        
        label = labels.LINEWIDTH
        callback = lambda _, label=label: self.emit_change(label)
        self.line_width.valueChanged.connect(callback)
        
       
        self.color_button.clicked.connect(self.select_color)
        
    def create_layout_body(self):
        
        row = self.layout.rowCount() + 1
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
        
        row += 1
        self.layout.addWidget(self.color_button, row, 0, 1, 2)
        
        row += 1
        self.layout.addWidget(self.line_width_label, row, 0)
        self.layout.addWidget(self.line_width, row, 1)
        super().create_layout_body()
        
        row += 1
        
        self.layout.addWidget(self.new_button, row, 0)
        self.layout.addWidget(self.delete_button, row, 1)
        
        
    def clear(self):
        super().clear()

        self.thickness1_input.setValue(self._DEFAULT_THICKNESS)
        self.thickness2_input.setValue(self._DEFAULT_THICKNESS)
        self.line_width.setValue(self._DEFAULT_LINEWIDTH)
        
        


        


class EditWallsView(EditViewBase):
    EVENT_SCROLL = 'event_scroll'
    start_x1, start_y1, start_x2, start_y2 = ['X1 [cm]', 'Y1 [cm]', 
                                              'X2 [cm]', 'Y2 [cm]']
    
    def create_widgets(self):
        super().create_widgets()
        self.shielding_label = QLabel("Shielding")
        self.shielding_list = QComboBox()
        
        self.position_input = {}
        self.position_label = {}
        for text in (self.start_x1, self.start_y1, 
                     self.start_x2, self.start_y2):
            self.position_input[text] = QDoubleSpinBox()
            self.position_input[text].setRange(-MAX_VALUE, MAX_VALUE)
            self.position_label[text] = QLabel(text)
            
            
        self.scroll_widget = QScrollBar(QtCore.Qt.Horizontal)
        self.scroll_widget.setPageStep(1)
        
        self.index_label = QLabel()
        
    def emit_change(self, label):
        self.logger.debug(f'Item {label} in view changed')
        value = self.to_dict()[label]
        super().emit_change(event_data = {label: value})
        
        
    def set_callbacks(self):
        label = labels.SHIELDING
        callback = lambda _, label=label: self.emit_change(label)
        self.shielding_list.currentTextChanged.connect(callback)
        
        
        label = labels.VERTICES
        callback = lambda _, label=label: self.emit_change(label)
        
        for text in (self.start_x1, self.start_y1, 
                     self.start_x2, self.start_y2):
            self.position_input[text].valueChanged.connect(callback)
        
        self.scroll_widget.valueChanged.connect(lambda _: self.scroll())
            
    def scroll(self):
        self.emit(self.EVENT_SCROLL, self.scroll_widget.value())
        
            
    def to_dict(self):
        dct = {}
        dct[labels.VERTICES] = self.get_vertices()
        dct[labels.SHIELDING] = self.shielding_list.currentText()

        return dct
        
    def set_index(self, index=None):
        if index is None:
            return
        
        self.scroll_widget.setValue(index)
        self.index_label.setText(f'Wall index {index}')
        
    def create_layout(self): 
        row = 0
        
        self.layout.addWidget(self.scroll_widget, row , 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.index_label)
        
        row += 1
        
        self.layout.addWidget(self.shielding_label, row, 0)
        self.layout.addWidget(self.shielding_list, row, 1)
        
        row += 1
        
        text = self.start_x1
        self.layout.addWidget(self.position_label[text], row, 0)
        self.layout.addWidget(self.position_input[text], row, 1)
        
        row += 1
        
        text = self.start_y1
        self.layout.addWidget(self.position_label[text], row, 0)
        self.layout.addWidget(self.position_input[text], row, 1)
        
        # row += 1
        
        # self.layout.addWidget(self.position1_button, row, 0, 1, 2)
        
        row += 1
        
        text = self.start_x2
        self.layout.addWidget(self.position_label[text], row, 0)
        self.layout.addWidget(self.position_input[text], row, 1)
        
        row += 1
        
        text = self.start_y2
        self.layout.addWidget(self.position_label[text], row, 0)
        self.layout.addWidget(self.position_input[text], row, 1)
        
        # row += 1
        
        # self.layout.addWidget(self.position2_button, row, 0, 1, 2)
        
        #row += 1
        
        #self.layout.addWidget(self.draw_new_button, row, 0)
        #self.layout.addWidget(self.delete_button, row, 1)
        
        
     
    # def set_enabled(self, enabled):
    #     super().set_enabled(enabled)
    #     self.draw_new_button.setEnabled(True)
            
    def from_dict(self, dct):
        #self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
        for label, value in dct.items():
            if label == labels.SHIELDING:
                safe_set_value_to_widget(self.shielding_list, 
                                         dct[labels.SHIELDING])      
            elif label == labels.VERTICES:
                self.set_vertices(value)
        #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
    
        
    def get_vertices(self):
        return [[self.position_input[self.start_x1].value(),
                 self.position_input[self.start_y1].value()],
                [self.position_input[self.start_x2].value(),
                 self.position_input[self.start_y2].value()]]
        
    def set_vertices(self, vertices):
        v1, v2 = vertices
        x1, y1 = v1
        x2, y2 = v2
        
        safe_set_value_to_widget(self.position_input[self.start_x1], x1)
        safe_set_value_to_widget(self.position_input[self.start_y1], y1)
        safe_set_value_to_widget(self.position_input[self.start_x2], x2)
        safe_set_value_to_widget(self.position_input[self.start_y2], y2)
        
        
    def clear(self):
        for text in (self.start_x1, self.start_y1, 
                     self.start_x2, self.start_y2):
            
            self.position_input[text].setValue(0)
            
            
        # self.scroll_widget.setValue(0)
        # self.scroll_widget.setMaximum(0)
        
        self.shielding_list.setCurrentIndex(0)
        

        
class EditSourcesNMView(EditListViewPositionBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.toggle_fraction1()
        self.toggle_fraction2()
        
    def from_dict(self, dct):
        super().from_dict(dct)
        #self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
        for label, value in dct.items():
            if label == labels.DURATION:
                safe_set_value_to_widget(self.duration, value)
            elif label == labels.ACTIVITY:
                safe_set_value_to_widget(self.activity, value)
            elif label == labels.ISOTOPE:
                safe_set_value_to_widget(self.isotope_input, value)
            elif label == labels.SELF_SHIELDING:
                safe_set_value_to_widget(self.self_shielding_list, value)
            elif label == labels.NUMBER_OF_EXAMS:
                safe_set_value_to_widget(self.number_of_exams_input, value)
            elif label == labels.APPLY_DECAY_CORRECTION:
                safe_set_value_to_widget(self.decay_correction, value)
                half_life = CONSTANTS.get_isotope_by_name(dct[labels.ISOTOPE]).half_life
                safe_set_value_to_widget(self.isotope_halflife_value, half_life)
            
                
            elif label == labels.APPLY_FRACTION1:
                safe_set_value_to_widget(self.decay_fraction1_checkbox, value)
                self.toggle_fraction1()
            elif label == labels.APPLY_FRACTION2:
                safe_set_value_to_widget(self.decay_fraction2_checkbox, value)
                self.toggle_fraction2()
            elif label == labels.DECAY_FRACTION1:
                safe_set_value_to_widget(self.decay_fraction1, value)
            elif label == labels.DECAY_FRACTION2:
                safe_set_value_to_widget(self.decay_fraction2, value)
            elif label == labels.BIOLOGICAL_HALFLIFE1:
                safe_set_value_to_widget(self.biological_halflife_value1, value)
            elif label == labels.BIOLOGICAL_HALFLIFE2:
                safe_set_value_to_widget(self.biological_halflife_value2, value)
                
            # elif label == labels.APPLY_BIOLOGICAL_DECAY:
            #     safe_set_value_to_widget(self.biological_decay, value)
            # elif label == labels.BIOLOGICAL_HALFLIFE:
            #     safe_set_value_to_widget(self.biological_halflife_value, value)
        #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
        
        
            
    def to_dict(self):
        dct = super().to_dict()
        dct[labels.DURATION] = self.duration.value()
        dct[labels.ACTIVITY] =  self.activity.value()
        dct[labels.ISOTOPE] = self.isotope_input.currentText()
        dct[labels.SELF_SHIELDING] = self.self_shielding_list.currentText()
        dct[labels.NUMBER_OF_EXAMS] = self.number_of_exams_input.value()
        dct[labels.APPLY_DECAY_CORRECTION] = self.decay_correction.isChecked()
        dct[labels.APPLY_FRACTION1] = self.decay_fraction1_checkbox.isChecked()
        dct[labels.APPLY_FRACTION2] = self.decay_fraction2_checkbox.isChecked()  
        dct[labels.DECAY_FRACTION1] = self.decay_fraction1.value()
        dct[labels.DECAY_FRACTION2] = self.decay_fraction2.value()
        dct[labels.BIOLOGICAL_HALFLIFE1] = self.biological_halflife_value1.value()
        dct[labels.BIOLOGICAL_HALFLIFE2] = self.biological_halflife_value1.value()       
        
        # dct[labels.APPLY_BIOLOGICAL_DECAY] = self.biological_decay.isChecked()
        # dct[labels.BIOLOGICAL_HALFLIFE] = self.biological_halflife_value.value()
        return dct
   
    
    def create_widgets(self):
        super().create_widgets()
    
        self.duration = QDoubleSpinBox()
        self.duration.setRange(0, MAX_VALUE)
        self.duration_label = QLabel(labels.DURATION)
        
        
       
        self.activity = QSpinBox()
        self.activity.setRange(0, MAX_VALUE)
        self.activity_label = QLabel(labels.ACTIVITY)
        
        self.isotope_input = QComboBox()
        self.isotope_input.addItems(CONSTANTS.get_isotope_name_list())
        
        self.isotope_label = QLabel(labels.ISOTOPE)
        
        self.self_shielding_list = QComboBox()
        self.self_shielding_list.addItems(CONSTANTS.isotopes[0].self_shielding_options)
        self.self_shielding_label = QLabel(labels.SELF_SHIELDING)
        
        
        self.number_of_exams_label = QLabel(labels.NUMBER_OF_EXAMS)
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_VALUE)
        

        self.decay_correction = QCheckBox(labels.APPLY_DECAY_CORRECTION)
        
        self.isotope_halflife_label = QLabel(labels.HALF_LIFE)
        self.isotope_halflife_value = QLabel("0")
        

        self.biological_clearance_label = QLabel("Biological clearance model")
        self.biological_clearance_label.setStyleSheet('font-weight: bold')
        
        self.decay_fraction1_checkbox = QCheckBox(labels.DECAY_FRACTION1)
        self.decay_fraction1 = QDoubleSpinBox(decimals=2)
        self.decay_fraction1.setRange(0, 1)
        self.decay_fraction1.setSingleStep(0.05)
        
        self.decay_fraction2_checkbox = QCheckBox(labels.DECAY_FRACTION2)
        self.decay_fraction2 = QDoubleSpinBox(decimals=2)
        self.decay_fraction2.setRange(0, 1)
        self.decay_fraction2.setSingleStep(0.05)
        
        self.biological_halflife_label1 = QLabel(labels.HALF_LIFE)
        self.biological_halflife_value1 = QDoubleSpinBox(decimals=2)
        self.biological_halflife_value1.setRange(0, MAX_VALUE)
        
        self.biological_halflife_label2 = QLabel(labels.HALF_LIFE)
        self.biological_halflife_value2 = QDoubleSpinBox(decimals=2)
        self.biological_halflife_value2.setRange(0, MAX_VALUE)

     
    def set_callbacks(self):
        super().set_callbacks()
        
        label = labels.DURATION
        callback = lambda _, label=label: self.emit_change(label)
        self.duration.valueChanged.connect(callback)
        
        label = labels.ACTIVITY
        callback = lambda _, label=label: self.emit_change(label)
        self.activity.valueChanged.connect(callback)
        
        label = labels.ISOTOPE
        callback = lambda _, label=label: self.emit_change(label)
        self.isotope_input.currentTextChanged.connect(callback)
        
        label = labels.SELF_SHIELDING
        callback = lambda _, label=label: self.emit_change(label)
        self.self_shielding_list.currentTextChanged.connect(callback)
        
        label = labels.NUMBER_OF_EXAMS
        callback = lambda _, label=label: self.emit_change(label)
        self.number_of_exams_input.valueChanged.connect(callback)
        
        label = labels.APPLY_DECAY_CORRECTION
        callback = lambda _, label=label: self.emit_change(label)        
        self.decay_correction.stateChanged.connect(callback)
        
        
        label = labels.BIOLOGICAL_HALFLIFE1
        callback = lambda _, label=label: self.emit_change(label)        
        self.biological_halflife_value1.valueChanged.connect(callback)
        
        label = labels.BIOLOGICAL_HALFLIFE2
        callback = lambda _, label=label: self.emit_change(label)        
        self.biological_halflife_value2.valueChanged.connect(callback)
        
        
        self.decay_fraction1_checkbox.toggled.connect(self.toggle_fraction1)
        self.decay_fraction2_checkbox.toggled.connect(self.toggle_fraction2)
        
        self.decay_fraction1.valueChanged.connect(self.set_decay_value1)
        self.decay_fraction2.valueChanged.connect(self.set_decay_value2)
        
        # label = labels.APPLY_BIOLOGICAL_DECAY
        # callback = lambda _, label=label: self.emit_change(label)
        # self.biological_decay.stateChanged.connect(callback)
        
        # label = labels.BIOLOGICAL_HALFLIFE
        # callback = lambda _, label=label: self.emit_change(label)        
        # self.biological_halflife_value.valueChanged.connect(callback)
        
        
    def set_decay_value1(self, _=None):
        if self.decay_fraction2_checkbox.isChecked():
            self.validate_fraction1()
        
        label = labels.DECAY_FRACTION1
        self.emit_change(label)
    
    def set_decay_value2(self, _=None):
        if self.decay_fraction1_checkbox.isChecked():
            self.validate_fraction2()
        
        label = labels.DECAY_FRACTION2
        self.emit_change(label)
        
    def validate_fraction1(self):
        if self.decay_fraction1_checkbox.isChecked()\
            and self.decay_fraction2_checkbox.isChecked():
                f1 = self.decay_fraction1.value()
                f2 = self.decay_fraction2.value()
        
                if (1-f1-f2) < 0:
                    
                    self.decay_fraction1.setValue(1-f2)
    
    def validate_fraction2(self):
        if self.decay_fraction1_checkbox.isChecked()\
            and self.decay_fraction2_checkbox.isChecked():
                f1 = self.decay_fraction1.value()
                f2 = self.decay_fraction2.value()
        
                if (1-f1-f2) < 0:
                    self.decay_fraction2.setValue(1-f1)
            
        
        
    def toggle_fraction1(self, _=None):
        state = self.decay_fraction1_checkbox.isChecked()
        self.decay_fraction1.setEnabled(state)
        self.biological_halflife_label1.setEnabled(state)
        self.biological_halflife_value1.setEnabled(state)
        label = labels.DECAY_FRACTION1
        self.validate_fraction1()
        self.emit_change(label)
        
    def toggle_fraction2(self, _=None):
        state = self.decay_fraction2_checkbox.isChecked()
        self.decay_fraction2.setEnabled(state)
        self.biological_halflife_label2.setEnabled(state)
        self.biological_halflife_value2.setEnabled(state)
        label = labels.DECAY_FRACTION2
        self.validate_fraction2()
        self.emit_change(label)
        
        
    def clear(self):
        super().clear()
        self.activity.clear()
        self.number_of_exams_input.clear()
        self.decay_correction.setChecked(False)
        self.isotope_halflife_value.clear()
        self.biological_decay.setChecked(False)
        self.biological_halflife_value.clear()
        self.duration.clear()
        
        

    def create_layout_body(self):
        

        row = self.layout.rowCount() + 1
        
        self.layout.addWidget(self.number_of_exams_label, row, 0)
        self.layout.addWidget(self.number_of_exams_input, row, 1, 1, 2)
        
        row += 1
        self.layout.addWidget(self.activity_label, row, 0)
        self.layout.addWidget(self.activity, row, 1, 1, 2)
        row += 1
        self.layout.addWidget(self.isotope_label, row, 0)
        self.layout.addWidget(self.isotope_input, row, 1)
        row += 1
        self.layout.addWidget(self.self_shielding_label, row, 0)
        self.layout.addWidget(self.self_shielding_list, row, 1)
        row += 1
        self.layout.addWidget(self.duration_label, row, 0)
        self.layout.addWidget(self.duration, row, 1)
        row += 1
        self.layout.addWidget(self.decay_correction, row, 0, 1, 2)
        row += 1
        self.layout.addWidget(self.isotope_halflife_label, row, 0)
        self.layout.addWidget(self.isotope_halflife_value, row, 1)
        row += 1
        self.layout.addWidget(self.biological_clearance_label, row, 0, 1, 2)
        row += 1
        self.layout.addWidget(self.decay_fraction1_checkbox, row, 0)
        self.layout.addWidget(self.decay_fraction1, row, 1)
        row += 1
        self.layout.addWidget(self.biological_halflife_label1, row, 0)
        self.layout.addWidget(self.biological_halflife_value1, row, 1)    
        row += 1
        self.layout.addWidget(self.decay_fraction2_checkbox, row, 0)
        self.layout.addWidget(self.decay_fraction2, row, 1)
        row += 1
        self.layout.addWidget(self.biological_halflife_label2, row, 0)
        self.layout.addWidget(self.biological_halflife_value2, row, 1)
        
        
        
        #self.layout.addWidget(self.biological_decay, row, 0, 1, 2)
        row += 1
        ##self.layout.addWidget(self.biological_halflife_label, row, 0)
        #self.layout.addWidget(self.biological_halflife_value, row, 1)
        super().create_layout_body()


class EditCriticalPointsView(EditListViewPositionBase):
             
    def from_dict(self, dct):
        #self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
        super().from_dict(dct)
        for label, value in dct.items():
            if label == labels.OCCUPANCY_FACTOR:
                safe_set_value_to_widget(self.occupancy_factor_input, value)
        #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
        
    def to_dict(self):
        dct = super().to_dict()
        dct[labels.OCCUPANCY_FACTOR] = self.occupancy_factor_input.value()
        return dct

    def create_widgets(self):
        super().create_widgets()
    
        self.occupancy_factor_label = QLabel("Occupancy Factor:")
        self.occupancy_factor_input = QDoubleSpinBox()
        self.occupancy_factor_input.setSingleStep(0.05)
        self.occupancy_factor_input.setRange(0, 1)
        self.occupancy_factor_input.setValue(1)
        self.clear()

    def set_callbacks(self):
        super().set_callbacks()
        label = labels.OCCUPANCY_FACTOR
        callback = lambda _, label=label: self.emit_change(label)
    
        self.occupancy_factor_input.valueChanged.connect(callback)
        
        
        
    def clear(self):
        super().clear()
        self.name_input.clear()
        self.occupancy_factor_input.clear()
        
    def create_layout_body(self):
        
        row = self.layout.rowCount() + 1

        self.layout.addWidget(self.occupancy_factor_label, row, 0)
        self.layout.addWidget(self.occupancy_factor_input, row, 1)
        super().create_layout_body() 

        
class EditSourceXrayView(EditListViewPositionBase):
    def from_dict(self, dct):
        #self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
        super().from_dict(dct)
        
        for label, value in dct.items():
            if label == labels.DAP:
                safe_set_value_to_widget(self.dap, value)
            elif label == labels.KVP:
                safe_set_value_to_widget(self.kvp, value)
            elif label == labels.NUMBER_OF_EXAMS:
                safe_set_value_to_widget(self.number_of_exams_input, value)
        #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
        
    def to_dict(self):
        dct = super().to_dict()
        dct[labels.DAP] = self.dap.value()
        dct[labels.KVP] = safe_to_int(self.kvp.currentText())
        dct[labels.NUMBER_OF_EXAMS] = self.number_of_exams_input.value()
        return dct
    
    @property
    def kvp_labels(self):
        return [str(item.kvp) for item in CONSTANTS.xray]
    
    def create_widgets(self):
        super().create_widgets()
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_VALUE)
        self.number_of_exams_label = QLabel(labels.NUMBER_OF_EXAMS)
        
        self.kvp = QComboBox()
        self.kvp.addItems(self.kvp_labels) 
        self.kvp_label = QLabel(labels.KVP)

        self.dap = QDoubleSpinBox()
        self.dap.setRange(0, MAX_VALUE)
        self.dap_label = QLabel(labels.DAP)
        
    def set_callbacks(self):
        super().set_callbacks()
        label = labels.NUMBER_OF_EXAMS
        callback = lambda _, label=label: self.emit_change(label)        
        self.number_of_exams_input.valueChanged.connect(callback)
        
        label = labels.KVP
        callback = lambda _, label=label: self.emit_change(label)        
        self.kvp.currentTextChanged.connect(callback)
        
        label = labels.DAP
        callback = lambda _, label=label: self.emit_change(label)        
        self.dap.valueChanged.connect(callback)

    def create_layout_body(self):
        
        row = self.layout.rowCount() + 1
        self.layout.addWidget(self.number_of_exams_label, row, 0)
        self.layout.addWidget(self.number_of_exams_input, row, 1)
        
        row += 1
        self.layout.addWidget(self.kvp_label, row, 0)
        self.layout.addWidget(self.kvp, row, 1)
        row += 1
        self.layout.addWidget(self.dap_label, row, 0)
        self.layout.addWidget(self.dap, row, 1)
        super().create_layout_body() 

    def clear(self):
        super().clear()

        self.number_of_exams_input.clear()
        self.kvp.setCurrentIndex(0)
        self.dap.clear()

class EditSourceCTView(EditListViewPositionBase):
    def from_dict(self, dct):
        super().from_dict(dct)
        #self.disable_connection(event_name=self.EVENT_VIEW_UPDATE)
        for label, value in dct.items():
           if label == labels.DLP:
               safe_set_value_to_widget(self.dlp, value)
           elif label == labels.KVP:
               safe_set_value_to_widget(self.kvp, value)
           elif label == labels.NUMBER_OF_EXAMS:
               safe_set_value_to_widget(self.number_of_exams_input, value)
           elif label == labels.CT_BODY_PART:
               safe_set_value_to_widget(self.body_part, value)
        #self.enable_connection(event_name=self.EVENT_VIEW_UPDATE)
        return dct
        
        
    
    def to_dict(self):
        dct = super().to_dict()
        dct[labels.NUMBER_OF_EXAMS] = safe_to_float(self.number_of_exams_input.value())
        dct[labels.KVP] = safe_to_float(self.kvp.currentText())
        dct[labels.CT_BODY_PART] = self.body_part.currentText()
        dct[labels.DLP] = safe_to_float(self.dlp.value())
        return dct        
    
    @property
    def kvp_labels(self):
        return [str(item.kvp) for item in CONSTANTS.ct]
    
    def create_widgets(self):
        super().create_widgets()
        self.number_of_exams_input = QSpinBox()
        self.number_of_exams_input.setRange(0, MAX_VALUE)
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

        
    def set_callbacks(self):
        super().set_callbacks()
        label = labels.NUMBER_OF_EXAMS
        callback = lambda _, label=label: self.emit_change(label)                
        self.number_of_exams_input.valueChanged.connect(callback)
        
        label = labels.NUMBER_OF_EXAMS        
        callback = lambda _, label=label: self.emit_change(label)        
        self.kvp.currentTextChanged.connect(callback)
        
        label = labels.DLP
        callback = lambda _, label=label: self.emit_change(label)        
        self.dlp.valueChanged.connect(callback)
        
    def create_layout_body(self):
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
        
        super().create_layout_body()

    def clear(self):
        super().clear()
        self.number_of_exams_input.clear()
        self.kvp.setCurrentIndex(0)
        self.body_part.setCurrentIndex(0)
        self.dlp.clear()

 
class EditPixelSizeView(EditViewBase):
    EVENT_GEOMETRY_RADIO_BUTTON = 'event_geometry_radio_button'
    explanation =\
("The pixel size can be set by hand or by a measurement on the floor plan " 
 "image. Measurement is done by drawing a line between two points for which "
 "the real world distance in cm is known.")


    def create_widgets(self):
        #self.explanation = QLabel(self.explanation.replace('\n', ' '))
        
        
        self.choose_fixed = QRadioButton("Set Fixed")
        
        self.choose_measured = QRadioButton("Measure")

        
        self.measure_button = QPushButton('Measure On Floorplan')
        
        self.physical_distance_label = QLabel("Real world distance [cm]")
        self.physical_distance = QDoubleSpinBox(decimals=2)
        self.physical_distance.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.pixel_distance_label = QLabel("Distance [pixels]")
        self.pixel_distance = QLabel("Use Button To Measure")
        
        self.pixel_size_label = QLabel(labels.PIXEL_SIZE_CM)
        self.pixel_size = QDoubleSpinBox(decimals=2)
        self.pixel_size.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.confirm_button = QPushButton("Confirm")
        
        self.choose_fixed.toggled.connect(self.radio_button)
        self.choose_measured.toggled.connect(self.radio_button)
        
        
        self.pixel_size_measured_label = QLabel(labels.PIXEL_SIZE_CM)
        self.pixel_size_measured = QLabel()
        self.set_callbacks()
        
    def set_callbacks(self):        
        label = labels.REAL_WORLD_DISTANCE_CM
        callback = lambda _, label=label: self.emit_change(label)        
        self.physical_distance.valueChanged.connect(callback)
        
       

    def radio_button(self):
        
        if self.choose_measured.isChecked():
            self.set_choose_measured()
        elif self.choose_fixed.isChecked():
            self.set_choose_fixed()
        
        event_data = {labels.LOCKED: self.choose_fixed.isChecked()}
        self.emit(self.EVENT_GEOMETRY_RADIO_BUTTON, event_data)
        
            
            
    def set_choose_fixed(self):
        self.choose_measured.setChecked(False)
        self.choose_fixed.setChecked(True)
        self.measure_button.setEnabled(False)
        self.physical_distance.setEnabled(False)
        self.pixel_size_label.setEnabled(True)
        self.pixel_size.setEnabled(True)
        self.pixel_size_measured.setText('')
        self.pixel_size_measured.setEnabled(False)
        
        
    def set_choose_measured(self):
        self.choose_measured.setChecked(True)
        self.choose_fixed.setChecked(False)
        self.measure_button.setEnabled(True)
        self.physical_distance.setEnabled(True)
        self.pixel_size.setEnabled(False)
        self.pixel_size_measured.setEnabled(True)
        self.pixel_size.setEnabled(False)
        
    def create_layout(self):
        
        row = self.layout.rowCount() + 1
        
        #self.layout.addWidget(self.explanation, row, 0, 1, 2)
        
        #row += 1
        
        self.layout.addWidget(self.choose_fixed, row, 0, 1, 2)

        row += 1
        
        self.layout.addWidget(self.pixel_size_label, row, 0)
        self.layout.addWidget(self.pixel_size, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.choose_measured, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.physical_distance_label, row, 0)
        self.layout.addWidget(self.physical_distance, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.pixel_distance_label, row, 0)
        self.layout.addWidget(self.pixel_distance, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.pixel_size_measured_label, row, 0)
        self.layout.addWidget(self.pixel_size_measured, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.measure_button, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.confirm_button, row, 0, 1, 2)

        
        self.set_choose_measured()
        self.setFixedWidth(WIDGET_WIDTH)
        
        
# class EditOriginView(EditViewBase):
#     _position_x_text = "X [cm]:"
#     _position_y_text = "Y [cm]:"

  
#     explanation =\
# ("The origin can be set by a mouse click or manual. The origin defines the "
# "(0, 0) coordinate. The origin can be updated by fixing the walls to the "
# "floorplan by updating the internal coordinates. Or the origin the origin "
# "can be updated by keeping the internal coordinates. This will effectively "
# "move the walls relative to the floorplan.\n\n"
# "For most use cases it is not needed to change the origin.")

#     def create_widgets(self):
#         # self.explanation = QLabel(self.explanation.replace('\n', ' '))
#         # self.explanation.setWordWrap(True)
        
#         self.x = QSpinBox()
#         self.x.setRange(-MAX_VALUE, MAX_VALUE)
#         self.y = QSpinBox()
#         self.y.setRange(-MAX_VALUE, MAX_VALUE)
        
#         self.position_x_label = QLabel(self._position_x_text)
#         self.position_y_label = QLabel(self._position_y_text)
 
#         self.measure_button = QPushButton('Select Origin on floorplan')
        
#         self.confirm_fixed = QPushButton('Confirm & Fix Walls')
#         self.confirm_moving = QPushButton('Confirm & Move Walls')        


        
#     def create_layout(self):
#         row = self.layout.rowCount() + 1
        
#         # self.layout.addWidget(self.explanation, row, 0, 2, 2)
        
#         # row += 2

#         self.layout.addWidget(self.position_x_label, row, 0)
#         self.layout.addWidget(self.x, row, 1)
        
#         row += 1
        
#         self.layout.addWidget(self.position_y_label, row, 0)
#         self.layout.addWidget(self.y, row, 1)
        
#         row += 1
        
#         self.layout.addWidget(self.measure_button, row, 0, 1, 2)
        
#         row += 1
        
#         self.layout.addWidget(self.confirm_fixed, row, 0)
#         self.layout.addWidget(self.confirm_moving, row, 1)
#         self.setFixedWidth(WIDGET_WIDTH)
    

#     def set_position(self, coords):
#         self.x.setValue(coords[0])
#         self.y.setValue(coords[1])  
        
#     def get_position(self):
#         return [self.x.value(), self.y.value()]
    
    
class EditFloorplanView(EditViewBase):
    explanation =\
"""
Select a bitmap image to draw wall and sources on. 
"""
    def create_widgets(self):
        # self.explanation = QLabel(self.explanation.replace('\n', ' '))
        # self.explanation.setWordWrap(True)
        
        self.image_button   = QPushButton("Select Image")
        self.image_label    = QLabel('Select file...')
        self.keep_geometry = QCheckBox("Keep current pixel size and origin")
  
        
        
        
    def create_layout(self):
        row = self.layout.rowCount() + 1
        
        # self.layout.addWidget(self.explanation, row, 0, 1, 2)
        
        # row += 1
        
        self.layout.addWidget(self.keep_geometry, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.image_button, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.image_label, row, 0, 1, 2)
        self.setFixedWidth(WIDGET_WIDTH)
        
       
            
class NewProjectView(EditViewBase):
   

    def create_widgets(self):

        
        self.image_button = QPushButton("Select Image")
        self.image_label = QLabel('Select file...')
        

        self.choose_empty = QRadioButton("Empty Canvas")
        
        self.choose_image = QRadioButton("Load image")
        
        
        
        self.x = QSpinBox()
        self.x.setRange(-MAX_VALUE, MAX_VALUE)
        self.y = QSpinBox()
        self.y.setRange(-MAX_VALUE, MAX_VALUE)
        
        self.size_x_label = QLabel("Width [cm]")
        self.size_y_label = QLabel("Height [cm]")
        
        self.confirm_button = QPushButton("Confirm")
        
        self.choose_empty.toggled.connect(self.radio_button)
        self.choose_image.toggled.connect(self.radio_button)
        
        

        
        
        
    def create_layout(self):
        row = 0
        
        self.layout.addWidget(self.choose_image, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.image_button, row, 0, 1, 2)
        
        
        row += 1
        
        self.layout.addWidget(self.image_label, row, 0, 1, 2)
        
        row += 1
        
        self.layout.addWidget(self.choose_empty, row, 0)
        
        row += 1
        
        self.layout.addWidget(self.size_x_label, row, 0)
        self.layout.addWidget(self.x, row, 1)
        
        row += 1
        
        self.layout.addWidget(self.size_y_label, row, 0, 1, 2)
        self.layout.addWidget(self.y, row, 1)
        
        row += 1
        
        
        self.layout.addWidget(self.confirm_button, row, 0, 1, 2)
        
        self.set_choose_empty()
        self.setFixedWidth(WIDGET_WIDTH)
    
    def set_choose_image(self):
        if not self.choose_image.isChecked():
            self.choose_image.setChecked(True)
        
        self.x.setEnabled(False)
        self.y.setEnabled(False)
        self.size_x_label.setEnabled(False)
        self.size_y_label.setEnabled(False)
       
        
        self.image_button.setEnabled(True)
        self.image_label.setEnabled(True)

        
    def set_choose_empty(self):
        if not self.choose_empty.isChecked():
            self.choose_empty.setChecked(True)
            
        self.x.setEnabled(True)
        self.y.setEnabled(True)
        self.size_x_label.setEnabled(True)
        self.size_y_label.setEnabled(True)
        
        
        self.image_button.setEnabled(False)
        self.image_label.setEnabled(False)
        
        
    def radio_button(self):
        if self.choose_image.isChecked():
            self.set_choose_image()
        elif self.choose_empty.isChecked():
            self.set_choose_empty()           
    
