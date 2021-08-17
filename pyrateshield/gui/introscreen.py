import os
import shutil
from pyrateshield.model import Model
import yaml
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtWidgets import QPushButton, QDialog, QGroupBox, QFileDialog, QMessageBox


class IntroWidget(QDialog):
    start = QtCore.pyqtSignal(Model)

    def __init__(self, statusbar, model):
        super(IntroWidget, self).__init__()
        self.statusbar = statusbar
        self.model = model
        
        self.create_widgets()
        self.layout()
        self.add_callbacks()
        
        # New widgets
        self.imagepath = ""
        
    def create_widgets(self):
        self.folder_name_label = QtWidgets.QLabel("Input folder name for the new project")
        self.folder_name_edit = QtWidgets.QLineEdit()
        # self.choose_image_button = QtWidgets.QPushButton("Select blueprint image (PNG/JPG)")
        
        self.imagelabel = QtWidgets.QLabel()
        #self.display_sievert_unit = QtWidgets.QComboBox()
        #self.display_sievert_unit.addItems(["mSv", "nSv", "uSv", "Sv"])
        #self.display_length_unit = QtWidgets.QComboBox()
        #self.display_length_unit.addItem("cm")
        
        self.create_project_button = QPushButton("New Project")
        self.load_project_button = QtWidgets.QPushButton("Load Project")
        
        self.box = QGroupBox("Start PyrateShield")
        
        
    def layout(self):
        # Layout
        layout1 = QtWidgets.QVBoxLayout(self.box)
        layout1.addWidget(self.load_project_button)
        layout1.addWidget(self.create_project_button)

        # layout2 = QtWidgets.QVBoxLayout(self.new_box)
        # layout2.addWidget(self.folder_name_label)
        # layout2.addWidget(self.folder_name_edit)
        # layout2.addWidget(self.choose_image_button)
        # layout2.addWidget(self.imagelabel)
        #layout2.addWidget(self.display_sievert_unit)
        #layout2.addWidget(self.display_length_unit)
        # layout2.addWidget(self.createbutton)

        vbox = QtWidgets.QHBoxLayout()
        vbox.addWidget(self.box)
        #vbox.addWidget(self.load_box)

        self.setLayout(vbox)
    
    def add_callbacks(self):
         self.load_project_button.clicked.connect(self.load_project_callback)
         #self.choose_image_button.clicked.connect(self.choose_image_button_callback)
         self.create_project_button.clicked.connect(self.create_project_callback)
         
    def ask_image_file(self, title):
        extensions = "Image Files (*.png *.jpg *.jpeg, *.tiff, *.bmp)"
        return self.ask_file(title, extensions)
    
    def ask_file(self, title, extensions):
        filedialog = QtWidgets.QFileDialog()
        filedialog.setFileMode(QFileDialog.ExistingFile)
        file = str(QFileDialog.getOpenFileName(filedialog, title, "",
                                               extensions)[0])
        
        return file
        

    def load_project_callback(self):
        extensions =  "YAML Files (*.yml *.yaml)"
        filedialog = QtWidgets.QFileDialog()
        filedialog.setFileMode(QFileDialog.ExistingFile)
        
        model_yml = self.ask_file("Load Project", extensions)
        
        if os.path.exists(model_yml):
            with open(model_yml) as file:
                contents = yaml.safe_load(file)
                self.model = Model.from_dict(contents)
                
            if not(os.path.exists(self.model.floor_plan.filename)):
                image_file = self.ask_image_file('Image File was not Found!')
                
                if os.path.exists(image_file):
                    self.model.floor_plan.image_file = image_file
                else:
                    # TODO show message box
                    raise IOError()
    
            self.statusbar.showMessage('Project started successfully!')
            self.start.emit(self.model)
            
            
    def create_project_callback(self):
        
        image_file = self.ask_image_file("Select floor plan image")
        
        if os.path.exists(image_file):
            self.model = Model()
            self.statusbar.showMessage('Project started successfully!')
            self.start.emit(self.model)
            
            
            
        
        

    