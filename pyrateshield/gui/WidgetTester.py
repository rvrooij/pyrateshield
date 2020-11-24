import sys
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtPrintSupport import *
from pyrateshield.gui.layout import Layout, RadioactiveMaterial


class SourceCreationWidget(QWidget):
    def __init__(self, parentlayout, parent=None):
        super(SourceCreationWidget, self).__init__(parent)

        filename = "examples/AZU - simplified/layout.yml"
        constantfilename = "examples/AZU - simplified/constants.yml"
        self.layout = parentlayout

        self.source_name = QLineEdit()

        self.exposure_duration = QDoubleSpinBox()

        self.activity = QSpinBox()

        self.isotope_input = QComboBox()
        isotope_names = self.layout.get_isotope_names()
        self.isotope_input.addItems(isotope_names)

        self.quantity_input = QSpinBox()

        self.decay_correction = QCheckBox("Decay Correction")

        X = QSpinBox()
        X.setRange(0, 2147483647)
        Y = QSpinBox()
        Y.setRange(0,2147483647)
        self.X = X
        self.Y = Y

        grid = QGridLayout()
        grid.setSpacing(5)

        grid.addWidget(QLabel('Naam van Bron'), 1, 0)
        grid.addWidget(self.source_name, 1, 1)

        grid.addWidget(QLabel('Tijd in Uren'), 2, 0)
        grid.addWidget(self.exposure_duration, 2, 1)

        grid.addWidget(QLabel('Activiteit (MBq)'), 3, 0)
        grid.addWidget(self.activity, 3, 1)

        grid.addWidget(QLabel('Isotope'), 4, 0)
        grid.addWidget(self.isotope_input, 4, 1)

        grid.addWidget(QLabel('Kwantiteit'), 5, 0)
        grid.addWidget(self.quantity_input, 5, 1)

        grid.addWidget(self.decay_correction, 6, 0)

        grid.addWidget(QLabel("Locatie"), 7, 0)
        grid.addWidget(self.X, 7, 1)
        grid.addWidget(self.Y, 7, 2)




        applyBtn = QPushButton('Apply', self)
        applyBtn.clicked.connect(self.create_source)

        grid.addWidget(applyBtn,6,2)
        self.setLayout(grid)
        self.setGeometry(300, 300, 350, 300)


    def return_source_name(self):
        return self.source_name.text()

    def return_duration(self):
        return self.exposure_duration.text()

    def return_activity(self):
        return self.activity.text()

    def return_isotope(self):
        return self.isotope_input.currentText()

    def return_quantity(self):
        return self.quantity_input.text()

    def return_decay_correction(self):
        return self.decay_correction.isChecked()

    def return_location(self):
        print(self.X.text())
        return [int(self.X.text()), int(self.Y.text())]

    def create_source(self):
        data = [self.return_source_name(), self.return_duration(), self.return_activity(), self.return_isotope(), self.return_quantity(), self.return_decay_correction(), self.return_location()]
        dict = {
            "Name": data[0],
            "Duration [h]": data[1],
            "Activity [MBq]": data[2],
            "Isotope": data[3],
            "Number of exams": data[4],
            "Decay Correction": data[5],
            "x [cm]": data[6][0],
            "y [cm]": data[6][1]
        }
        source = RadioactiveMaterial(dict)
        self.layout.Sources.append(source)
        print(source.write_dict())

    @staticmethod
    def getData(parent=None):
        dialog = SourceCreationWidget(parent)
        dialog.exec_()
        return [dialog.return_source_name(), dialog.return_duration(), dialog.return_activity(), dialog.return_isotope(), dialog.return_quantity(), dialog.return_decay_correction(), dialog.return_location()]

def main():
    app = QApplication([])
    window = SourceCreationWidget()
    data = window.getData()
    dict = {
        "Name": data[0],
        "Duration [h]": data[1],
        "Activity [MBq]": data[2],
        "Isotope": data[3],
        "Number of exams": data[4],
        "Decay Correction": data[5],
        "Location": data[6]
    }
    source = RadioactiveMaterial(dict)
    window.layout.Sources.append(source)
    print(dict)
    print(source.write_dict())
    for source in window.layout.Sources:
        print(source.Name)


if __name__ == '__main__':
    main()