from PyQt5.QtWidgets import (QPushButton, QLabel, QCheckBox, QColorDialog,
                             QComboBox, QSpinBox, QDoubleSpinBox, QApplication)
from PyQt5.QtGui import QIcon, QFont
import qtawesome
from pyrateshield.gui.item_views import EditViewBase
import matplotlib.pyplot as plt


class View(EditViewBase):
    def create_widgets(self):        
        self.grid_size = QSpinBox()
        self.grid_size.setRange(1, 99999)

        self.cmap_name = QComboBox()
        self.cmap_name.addItems(plt.colormaps())
        
        self.vmin = QDoubleSpinBox()
        self.vmax = QDoubleSpinBox()
        self.alpha = QDoubleSpinBox()
        self.alpha_gradient = QCheckBox()
        
        self.linestyle_widgets = []
        for i in range(5):
            lw = {
                "active": QCheckBox(),
                "level": QDoubleSpinBox(),
                "color_str": "",
                "color_btn": QPushButton(),
                "dashing": QComboBox(),
                "thickness": QDoubleSpinBox(),
            }
            lw["color_btn"].setMinimumWidth(50)
            lw["color_btn"].clicked.connect(lambda state, x=i: self.linestyle_btn_callback(x))
            lw["dashing"].addItems(("solid", "dotted", "dashed", "dashdot"))
            
            self.linestyle_widgets.append(lw)
        
        self.apply_button = QPushButton('Apply (in development)')
        self.apply_button.setEnabled(False)
        self.close_button = QPushButton('Close')
    
    def linestyle_btn_callback(self, index):
        color = QColorDialog().getColor()
        if color.isValid():
            self.set_linestyle_color(index, color.name())
            
    def set_linestyle_color(self, index, color):
        icon = qtawesome.icon('ph.rectangle-fill', color=color)
        #self.linestyle_widgets[index]["color_btn"].setStyleSheet('background-color: %s' % color)
        #self.linestyle_widgets[index]["color_btn"].setText(color)
        self.linestyle_widgets[index]["color_btn"].setIcon(icon)
        self.linestyle_widgets[index]["color_str"] = color
    
    def create_layout(self):            
        self.setWindowTitle('Dosemap style')
        icon = icon = qtawesome.icon('mdi.palette')
        self.setWindowIcon(QIcon(icon))
        
        row = 0
        
        label = QLabel('Dose map resolution')
        label.setStyleSheet('font-weight: bold')
        self.layout.addWidget(label, row, 0)
        
        row += 1
        
        self.layout.addWidget(QLabel('Matrix size:'), row, 0)
        self.layout.addWidget(self.grid_size, row, 1)
        
        row += 1
        
        self.layout.addWidget(QLabel('Number of (horizontal) points to calculate the dosemap on'), row, 0, 1, 5)
        
        row += 1
        self.layout.addWidget(QLabel(''), row, 0)
        
        row += 1
                
        label = QLabel('Heat map')
        label.setStyleSheet('font-weight: bold')
        self.layout.addWidget(label, row, 0)
        
        row += 1
        
        self.layout.addWidget(QLabel('Color map:'), row, 0)
        self.layout.addWidget(self.cmap_name, row, 1)
        
        row += 1
        
        self.layout.addWidget(QLabel('Vmin:'), row, 0)
        self.layout.addWidget(self.vmin, row, 1)
        
        row += 1
        
        self.layout.addWidget(QLabel('Vmax:'), row, 0)
        self.layout.addWidget(self.vmax, row, 1)
        
        row += 1
        
        self.layout.addWidget(QLabel('Alpha:'), row, 0)
        self.layout.addWidget(self.alpha, row, 1)
        
        row += 1
        
        self.layout.addWidget(QLabel('Alpha gradient:'), row, 0)
        self.layout.addWidget(self.alpha_gradient, row, 1)
                        
        row += 1
        self.layout.addWidget(QLabel(''), row, 0)
        
        row += 1
        label = QLabel('Contour lines')
        label.setStyleSheet('font-weight: bold')
        self.layout.addWidget(label, row, 0)
        
        row += 1
        self.layout.addWidget(QLabel('Level'), row, 0)
        self.layout.addWidget(QLabel('Style'), row, 1)
        self.layout.addWidget(QLabel('Color'), row, 2)
        self.layout.addWidget(QLabel('Thickness'), row, 3)
        self.layout.addWidget(QLabel('Show'), row, 4)
        
        for i, lw in enumerate(self.linestyle_widgets):
            row += 1
            
            self.layout.addWidget(lw["level"], row, 0)
            self.layout.addWidget(lw["dashing"], row, 1)
            self.layout.addWidget(lw["color_btn"], row, 2)
            self.layout.addWidget(lw["thickness"], row, 3)
            self.layout.addWidget(lw["active"], row, 4)
        
        row += 1
        
        self.layout.addWidget(self.apply_button, row, 0)
        self.layout.addWidget(self.close_button, row, 1)

        

class Controller:

    def __init__(self, model):
        self.model = model
        #self.model.dosemap.grid_matrix_size
        #self.model.dosemap_style
        
        self.view = View()
        print(self.model.dosemap.grid_matrix_size)
        self.view.grid_size.setValue(self.model.dosemap.grid_matrix_size)        
                
        value = self.view.cmap_name.findText(self.model.dosemap_style.cmap_name)
        self.view.cmap_name.setCurrentIndex(value)
        
        self.view.vmin.setValue(self.model.dosemap_style.vmin)
        self.view.vmax.setValue(self.model.dosemap_style.vmax)
        self.view.alpha.setValue(self.model.dosemap_style.alpha)
        self.view.alpha_gradient.setChecked(self.model.dosemap_style.alpha_gradient)
        
        
        #for i, linestyle in enumerate(self.model.dosemap_style.contour_lines):
        for i, lw in enumerate(self.view.linestyle_widgets):
            try:
                active = True
                level, color, dashing, thickness = self.model.dosemap_style.contour_lines[i]
            except IndexError:
                active, level, color, dashing, thickness = (False, 1.0, "black", "solid", 1.5)
        
            lw["active"].setChecked(active)
            lw["level"].setValue(level)
            self.view.set_linestyle_color(i, color)
            lw["dashing"].setCurrentIndex( lw["dashing"].findText(dashing) )
            lw["thickness"].setValue(thickness)
                    
        
        self.view.apply_button.clicked.connect(self.apply)
        self.view.close_button.clicked.connect(self.view.close)
    
    def apply(self):
        return
        isotope = self.view.isotope_list.currentText()
        material = self.view.material_list.currentText()
        thickness = self.view.thickness_value.value()
        
        if material != EMPTY_MATERIAL:
            pyshield_attenuation = attenuation_isotope(isotope, material, thickness)
            pyshield_buildup = buildup_isotope(isotope, material, thickness)
            pyshield_transmission = transmission_isotope(isotope, material, thickness)
        else:
            pyshield_attenuation = 1
            pyshield_buildup = 1
            pyshield_transmission = 1
        
        pyshield_unshielded_doserate = dose_rate(isotope)
        pyshield_shielded_doserate = pyshield_unshielded_doserate * pyshield_transmission
        
        if material != EMPTY_MATERIAL:
            radtracer_transmission = TransmissionMCNP(MCNP_LOOKUP[isotope]['None']).get(material, thickness)
        else:
            radtracer_transmission = 1
            
        radtracer_unshielded_doserate = MCNP_LOOKUP[isotope]['None']["h(10) [uSv/h per MBq/m^2]"]
        radtracer_shielded_doserate = radtracer_unshielded_doserate * radtracer_transmission
        
        
        self.view.pyshield_attenuation.setText(self.to_str(pyshield_attenuation))
        self.view.pyshield_buildup.setText(self.to_str(pyshield_buildup))
        self.view.pyshield_transmission.setText(self.to_str(pyshield_transmission))
        self.view.pyshield_unshielded_doserate.setText(self.to_str(pyshield_unshielded_doserate))
        self.view.pyshield_shielded_doserate.setText(self.to_str(pyshield_shielded_doserate))
        
        self.view.radtracer_unshielded_doserate.setText(self.to_str(radtracer_unshielded_doserate))
        self.view.radtracer_shielded_doserate.setText(self.to_str(radtracer_shielded_doserate))
        self.view.radtracer_transmission.setText(self.to_str(radtracer_transmission))
        
        

if __name__ == "__main__":
    app = QApplication([])
    
    controller = Controller()
    window = controller.view
    window.show()    
    app.exec_()
    
    
    
    
