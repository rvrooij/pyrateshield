from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QMessageBox
from pyrateshield.gui.main_controller import MainController
from pyrateshield.dosemapper import Dosemapper
from pyrateshield import __pkg_root__
from PyQt5.QtGui import QIcon
import os
import multiprocessing

_LICENCE_FILE = os.path.join(__pkg_root__, 'LICENSE')

DISCLAIMER =\
("PyrateShield is free to use under the GNU GPLv3 license. The developers do "
 "not take any responsibility for any damages that might arise from using this "
 "software.\n\n"
 "This is a beta version, distributed for the purpose of testing and "
 "validation. Use at your own risk!\n\n"
 "Marcel Segbers (m.segbers@erasmusmc.nl)\n"
 "Rob van Rooij (r.vanrooij-3@umcutrecht.nl)")



def showdialog():
    with open (_LICENCE_FILE, "r") as fn:
        LICENCE=''.join(fn.readlines())
    
    msg = QMessageBox()
    msg.setIcon(QtWidgets.QMessageBox.Information)

    msg.setText("Disclaimer!")
    msg.setInformativeText(DISCLAIMER)
    msg.setWindowTitle("Disclaimer")
    msg.setDetailedText(LICENCE)
    msg.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
    return msg
    
def main(*args):
    #QtWidgets.QApplication.setStyle("Windows")
    app = QtWidgets.QApplication([])    
    button =showdialog().exec()
    
    if button != QMessageBox.Ok:
        return

    with Dosemapper() as dm:        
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

