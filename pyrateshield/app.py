from PyQt5 import QtWidgets
from pyrateshield.gui.main_controller import MainController



def main():
    app = QtWidgets.QApplication([])
    controller = MainController()
    window = controller.view
    window.showMaximized()
    window.show()    
    app.exec_()

if __name__ == "__main__":
    main()
