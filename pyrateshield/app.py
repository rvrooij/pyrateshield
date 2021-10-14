from PyQt5 import QtWidgets
from pyrateshield.gui.main_controller import MainController
from pyrateshield.dosemapper import Dosemapper


def main(dm):
    app = QtWidgets.QApplication([])    
    controller = MainController(dm)
    window = controller.view
    window.showMaximized()
    window.show()    
    app.exec_()
    return controller

if __name__ == "__main__":
    with Dosemapper() as dm:
        controller = main(dm)
