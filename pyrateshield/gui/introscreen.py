import os
import shutil

import numpy as np
import yaml
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QDir
from PyQt5.QtWidgets import QStackedWidget, QListWidget, QPushButton, QDialog, QGroupBox, QFileDialog, QMessageBox

from pyrateshield.gui import viewer
from pyrateshield.gui.ModelEditWidgets import SourceCreationWidget, SourceEditWidget, QTabWidget, \
    CriticalPointCreationWidget, CriticalPointEditWidget, WallCreationWidget
from pyrateshield.gui.layout import Layout
from pyrateshield.gui.mainwidget import RadMapperWidget
from pyrateshield.quickmap import dosemap


class IntroWidget(QDialog):
    start = QtCore.pyqtSignal(str)

    def __init__(self, statusbar):
        super(IntroWidget, self).__init__()
        self.statusbar = statusbar

        ### New widgets
        self.imagepath = ""
        self.folder_name_label = QtWidgets.QLabel("Input folder name for the new project")
        self.folder_name_edit = QtWidgets.QLineEdit()
        choose_image_button = QtWidgets.QPushButton("Select blueprint image (PNG/JPG)")
        choose_image_button.clicked.connect(self.choose_image_button_callback)
        self.imagelabel = QtWidgets.QLabel()
        self.display_sievert_unit = QtWidgets.QComboBox()
        self.display_sievert_unit.addItems(["mSv", "nSv", "uSv", "Sv"])
        self.display_length_unit = QtWidgets.QComboBox()
        self.display_length_unit.addItem("cm")

        self.createbutton = QPushButton("Confirm details and create new project")
        self.createbutton.clicked.connect(self.create_project)

        ### Loading Widgets

        load_project_button = QtWidgets.QPushButton("load project")
        load_project_button.clicked.connect(self.start_project_callback)


        loadBox = QGroupBox("Load an existing project")
        newBox = QGroupBox("Create a new project")
        ### Layout
        layout1 = QtWidgets.QVBoxLayout(loadBox)
        layout1.addWidget(load_project_button)

        layout2 = QtWidgets.QVBoxLayout(newBox)
        layout2.addWidget(self.folder_name_label)
        layout2.addWidget(self.folder_name_edit)
        layout2.addWidget(choose_image_button)
        layout2.addWidget(self.imagelabel)
        layout2.addWidget(self.display_sievert_unit)
        layout2.addWidget(self.display_length_unit)
        layout2.addWidget(self.createbutton)

        vbox = QtWidgets.QHBoxLayout()
        vbox.addWidget(newBox)
        vbox.addWidget(loadBox)

        self.setLayout(vbox)

    def start_project_callback(self):
        self.statusbar.showMessage('Project started successfully!')
        path = str(QtWidgets.QFileDialog.getExistingDirectory(self, caption="Working Directory", directory=os.getcwd()+"/projects"))
        self.start.emit(path)

    def choose_image_button_callback(self):
        self.statusbar.showMessage('Image added succesfully!')
        filedialog = QtWidgets.QFileDialog()
        filedialog.setFileMode(QFileDialog.ExistingFile)
        path = str(QFileDialog.getOpenFileName(filedialog, "Choose Image", "",
                                               "Image Files (*.png *.jpg *.jpeg, *.tiff, *.bmp)")[0])
        self.imagepath = path
        self.imagelabel.setText(path)

    def create_project(self):
        msg = QMessageBox()
        msg.setWindowTitle('Information')
        filepath = 'projects/' + self.folder_name_edit.text()
        if not os.path.exists(filepath):
            os.makedirs(filepath)
        elif len(os.listdir(filepath))!=0:
                msg.setText("Folder must be empty!")
                msg.exec()
                return False
        if self.imagepath == "":
            msg.setText("Must select an image before creating the project")
            msg.exec()
            return False
        filename, fileextension = os.path.splitext(self.imagepath)
        print(os.path.basename(filename))
        shutil.copy(self.imagepath, filepath+"/"+os.path.basename(filename)+fileextension)
        shutil.copy('pyrateshield/defaults.yml', filepath+'/layout.yml')

        with open(filepath+'/layout.yml') as file:
            document = yaml.safe_load(file)
            document["Dosemap"]["Display units"] = self.display_sievert_unit.currentText()
            document["Floorplan"]["Filename"] = os.path.basename(filename)+fileextension
            with open(filepath + '/layout.yml', "w") as file:
                yaml.dump(document, file)

        self.start.emit(os.path.join(filepath))


