import yaml
from PyQt5 import QtWidgets

from pyrateshield.gui.layout import Layout
from pyrateshield.gui.mainwidget import RadMapperWidget


class RadMapperApp(QtWidgets.QMainWindow):
    def __init__(self):
        super(RadMapperApp, self).__init__()
        self.statusbar = self.statusBar()
        
        self.w = RadMapperWidget(self.statusbar)
        self.setCentralWidget(self.w)
        
        self.center()
        self.setWindowTitle("RadMapper")
    
    def center(self):
        qr = self.frameGeometry()
        cp = QtWidgets.QDesktopWidget().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())
    
    def closeEvent(self, event):
        self.w.abort_callback()
        event.accept()

def main():
    app = QtWidgets.QApplication([])
    window = RadMapperApp()
    window.show()    
    app.exec_()

if __name__ == "__main__":
    main()
