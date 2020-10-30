import os
from PyQt5 import QtCore, QtWidgets

from radmapper.quickmap import dosemap



class RadMapperWidget(QtWidgets.QWidget):
    def __init__(self, statusbar):
        super(RadMapperWidget, self).__init__()
        self.statusbar = statusbar
        self.statusbar.showMessage('Hallo')
        
        self.some_options = ["A", "B", "C"]

        ### Widgets
        self.cmbox = QtWidgets.QComboBox()
        self.cmbox.addItems(self.some_options)
        self.cmbox.setEditable(True)
        self.cmbox.lineEdit().setReadOnly(True)
        self.cmbox.lineEdit().setAlignment(QtCore.Qt.AlignCenter)
        self.cmbox.setCurrentIndex(1)
        self.cmbox.currentIndexChanged[int].connect(self.cmbox_callback)
                
        some_button = QtWidgets.QPushButton("Select directory")
        some_button.clicked.connect(self.some_action_callback)
        
        label = QtWidgets.QLabel("<b> Run something?</b>")
        label.setAlignment(QtCore.Qt.AlignCenter)


        self.folder_lineedit = QtWidgets.QLineEdit()
        self.folder_lineedit.setText("")
        
        quickmap_button = QtWidgets.QPushButton("Go")
        quickmap_button.clicked.connect(self.quickmap_button_callback)
                
        ### Layout       
        layout1 = QtWidgets.QHBoxLayout()
        layout1.addWidget(self.cmbox)        
        layout1.addWidget(some_button)
        
        layout2 = QtWidgets.QVBoxLayout()
        layout2.addWidget(label)
        layout2.addWidget(self.folder_lineedit)
        layout2.addWidget(quickmap_button)
        layout2.addStretch(1)
        
        vbox = QtWidgets.QVBoxLayout()
        vbox.addLayout(layout1)
        vbox.addLayout(layout2)
                
        self.setLayout(vbox)


    def some_action_callback(self):
        self.statusbar.showMessage('Click!')
        path = str(QtWidgets.QFileDialog.getExistingDirectory(self, caption="Working Directory"))
        self.folder_lineedit.setText(path)

    def quickmap_button_callback(self):
        path = str(self.folder_lineedit.text())    
        if os.path.isdir(path):    
            self.statusbar.showMessage('Running {}'.format(path))
            dosemap.run(path)
        else:
            self.statusbar.showMessage('Select directory...')
        

    def cmbox_callback(self):
        new_idx = self.cmbox.currentIndex()
        new_val = self.some_options[new_idx]
        self.statusbar.showMessage('Selected option {}: {}'.format(new_idx, new_val))

    def abort_callback(self):
        self.statusbar.showMessage('Byebye!')

