import yaml
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QStackedWidget

from pyrateshield.gui.introscreen import IntroWidget
from pyrateshield.gui.mainwidget import RadMapperWidget


class RadMapperApp(QtWidgets.QMainWindow):
    def __init__(self):
        super(RadMapperApp, self).__init__()
        self.statusbar = self.statusBar()


        self.stack = QStackedWidget()
        self.w = IntroWidget(self.statusbar)
        self.w.start.connect(self.startProject)
        self.stack.addWidget(self.w)
        self.setCentralWidget(self.stack)

        self.center()
        self.setWindowTitle("Pyrateshield")

    def startProject(self, path):
        self.project = RadMapperWidget(filepath=path, statusbar=self.statusbar)
        self.stack.addWidget(self.project)
        self.stack.setCurrentWidget(self.project)
        self.resize(1200, 800)
        self.center()
        self.project.back.connect(self.return_to_menu)

    def center(self):
        qr = self.frameGeometry()
        cp = QtWidgets.QDesktopWidget().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

    def return_to_menu(self):
        self.stack.setCurrentWidget(self.w)
    
    def closeEvent(self, event):
        event.accept()

def main():
    app = QtWidgets.QApplication([])
    window = RadMapperApp()
    window.show()    
    app.exec_()

if __name__ == "__main__":
    main()
