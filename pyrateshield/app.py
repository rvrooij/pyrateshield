from PyQt5 import QtWidgets
from pyrateshield.gui.main_controller import MainController
from pyrateshield.dosemapper import Dosemapper
from PyQt5.QtGui import QIcon
import multiprocessing
import os

def main():
    with Dosemapper() as dm:
        app = QtWidgets.QApplication([])    
        icon = os.path.join(os.path.split(__file__)[0], 'gui', 'icon.png')
        app.setWindowIcon(QIcon(icon))     
        
        controller = MainController(dm)
        window = controller.view
        window.showMaximized()
        window.show()    
        app.exec_()
    return controller

if __name__ == "__main__":
    multiprocessing.freeze_support()
    controller = main()
