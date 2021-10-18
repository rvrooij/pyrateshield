from PyQt5 import QtWidgets
from pyrateshield.gui.main_controller import MainController
from pyrateshield.dosemapper import Dosemapper


def main():
    with Dosemapper() as dm:
        app = QtWidgets.QApplication([])    
        controller = MainController(dm)
        window = controller.view
        window.showMaximized()
        window.show()    
        app.exec_()
    return controller

if __name__ == "__main__":
    controller = main()
