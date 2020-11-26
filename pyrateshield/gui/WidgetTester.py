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
        self.activity.setRange(0, 1000000000)


        self.isotope_input = QComboBox()
        isotope_names = self.layout.get_isotope_names()
        self.isotope_input.addItems(isotope_names)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, 10000000)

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




        applyBtn = QPushButton('Maak bron aan', self)
        applyBtn.clicked.connect(self.create_source)

        grid.addWidget(applyBtn,8,0)
        self.setLayout(grid)
        self.setGeometry(300, 300, 350, 300)


    def return_source_name(self):
        return self.source_name.text()

    def return_duration(self):
        return self.exposure_duration.value()

    def return_activity(self):
        return self.activity.value()

    def return_isotope(self):
        return self.isotope_input.currentText()

    def return_quantity(self):
        return self.quantity_input.value()

    def return_decay_correction(self):
        return self.decay_correction.isChecked()

    def return_location(self):
        return [int(self.X.value()), int(self.Y.value())]

    def create_source(self):
        data = [self.return_source_name(), self.return_duration(), self.return_activity(), self.return_isotope(), self.return_quantity(), self.return_decay_correction(), self.return_location()]
        dict = {
            "Name": data[0],
            "Duration [h]": data[1],
            "Activity [MBq]": data[2],
            "Isotope": data[3],
            "Number of exams": data[4],
            "Decay correction": data[5],
            "x [cm]": data[6][0],
            "y [cm]": data[6][1]
        }
        source = RadioactiveMaterial(dict)
        self.layout.Sources.append(source)

    @staticmethod
    def getData(parent=None):
        dialog = SourceEditWidget(parent)
        dialog.exec_()
        return [dialog.return_source_name(), dialog.return_duration(), dialog.return_activity(), dialog.return_isotope(), dialog.return_quantity(), dialog.return_decay_correction(), dialog.return_location()]


class SourceEditWidget(QWidget):
    def __init__(self, parentlayout, parent=None):
        super(SourceEditWidget, self).__init__(parent)

        filename = "examples/AZU - simplified/layout.yml"
        constantfilename = "examples/AZU - simplified/constants.yml"
        self.layout = parentlayout

        self.source_name = QLineEdit()

        self.exposure_duration = QDoubleSpinBox()

        self.activity = QSpinBox()
        self.activity.setRange(0, 1000000000)

        self.isotope_input = QComboBox()
        isotope_names = self.layout.get_isotope_names()
        self.isotope_input.addItems(isotope_names)

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(0, 10000000)

        self.decay_correction = QCheckBox("Decay Correction")

        X = QSpinBox()
        X.setRange(0, 2147483647)
        Y = QSpinBox()
        Y.setRange(0,2147483647)
        self.X = X
        self.Y = Y

        self.index = 0;

        grid = QGridLayout()
        grid.setSpacing(5)

        previous_button = QPushButton("Vorige")
        previous_button.clicked.connect(self.previous_button_callback)
        self.current_index = QLabel(str(self.index+1))
        next_button = QPushButton("Volgende")
        next_button.clicked.connect(self.next_button_callback)

        grid.addWidget(previous_button, 0, 0)
        grid.addWidget(self.current_index, 0, 1)
        grid.addWidget(next_button, 0, 2)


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


        applyBtn = QPushButton('Pas bron aan', self)
        applyBtn.clicked.connect(self.edit_source)

        delBtn = QPushButton("Verwijder bron", self)
        delBtn.clicked.connect(self.delete_source)

        grid.addWidget(applyBtn,8, 0)
        grid.addWidget(delBtn,8, 1)
        self.setLayout(grid)
        self.setGeometry(300, 300, 350, 300)
        self.fill_fields()

    def fill_fields(self):
        self.current_index.setText(str(self.index+1))
        source = self.layout.Sources[self.index]
        self.source_name.setText(source.Name)
        self.X.setValue(source.Location[0])
        self.Y.setValue(source.Location[1])
        if source.get_type()=="NM":

            self.activity.setHidden(False)
            self.exposure_duration.setHidden(False)
            self.isotope_input.setHidden(False)
            self.decay_correction.setHidden(False)
            self.activity.setValue(source.Activity)
            self.exposure_duration.setValue(source.Duration)
            isotope = source.Isotope
            self.isotope_input.setCurrentIndex(self.isotope_input.findText(isotope))
            self.decay_correction.setChecked(source.Apply_Decay_Correction)
        else:
            self.activity.setHidden(True)
            self.exposure_duration.setHidden(True)
            self.isotope_input.setHidden(True)
            self.decay_correction.setHidden(True)

        self.quantity_input.setValue(source.Quantity)

    def return_source_name(self):
        return self.source_name.text()

    def return_duration(self):
        return self.exposure_duration.value()

    def return_activity(self):
        return self.activity.value()

    def return_isotope(self):
        return self.isotope_input.currentText()

    def return_quantity(self):
        return self.quantity_input.value()

    def return_decay_correction(self):
        return self.decay_correction.isChecked()

    def return_location(self):
        return [int(self.X.value()), int(self.Y.value())]

    def previous_button_callback(self):
        if self.index > -1:
            self.index -= 1

        self.fill_fields()

    def next_button_callback(self):
        print(len(self.layout.Sources))
        if self.index+1 < len(self.layout.Sources):
            self.index += 1

        self.fill_fields()

    def edit_source(self):
        data = [self.return_source_name(), self.return_duration(), self.return_activity(), self.return_isotope(), self.return_quantity(), self.return_decay_correction(), self.return_location()]
        dict = {
            "Name": data[0],
            "Duration [h]": data[1],
            "Activity [MBq]": data[2],
            "Isotope": data[3],
            "Number of exams": data[4],
            "Decay correction": data[5],
            "x [cm]": data[6][0],
            "y [cm]": data[6][1]
        }
        source = RadioactiveMaterial(dict)
        self.layout.Sources[self.index]=source

    def delete_source(self):
        del self.layout.Sources[self.index]
        if self.index+1 > len(self.layout.Sources):
            self.index -= 1

        self.fill_fields()



    @staticmethod
    def getData(parent=None):
        dialog = SourceEditWidget(parent)
        dialog.exec_()
        return [dialog.return_source_name(), dialog.return_duration(), dialog.return_activity(), dialog.return_isotope(), dialog.return_quantity(), dialog.return_decay_correction(), dialog.return_location()]