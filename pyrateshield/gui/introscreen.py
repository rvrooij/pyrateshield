import os
import numpy as np
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QStackedWidget, QListWidget, QPushButton, QDialog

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


        ### Widgets

        some_button = QtWidgets.QPushButton("Select directory")
        some_button.clicked.connect(self.choose_directory_callback)

        label = QtWidgets.QLabel("<b> Run something?</b>")
        label.setAlignment(QtCore.Qt.AlignCenter)

        self.folder_lineedit = QtWidgets.QLineEdit()
        self.folder_lineedit.setText("")

        #To make debugging easier
        self.folder_lineedit.setText("C:/Users/Jochen van Osch/isala/pyrateshield/examples/Project")

        self.openprojectbtn = QPushButton("Open project")
        self.openprojectbtn.clicked.connect(self.start_project)

        ### Layout
        layout1 = QtWidgets.QHBoxLayout()
        layout1.addWidget(some_button)

        layout1.addWidget(label)
        layout1.addWidget(self.folder_lineedit)

        layout1.addWidget(self.openprojectbtn)


        vbox = QtWidgets.QVBoxLayout()
        vbox.addLayout(layout1)

        self.setLayout(vbox)


    def choose_directory_callback(self):
        self.statusbar.showMessage('Click!')
        path = str(QtWidgets.QFileDialog.getExistingDirectory(self, caption="Working Directory"))
        self.folder_lineedit.setText(path)

    def start_project(self):
        self.start.emit(self.folder_lineedit.text())