from PyQt5.QtCore import pyqtSignal


from pyrateshield import labels
from pyrateshield.model_items import SourceNM, Wall, SourceCT, SourceXray, Constants, CriticalPoint, Shielding

import math
from PyQt5.QtGui import  QPixmap, QColor, QIcon

CONSTANTS = Constants()






        
class EditSourceXrayController:
    def __init__(self, source_model=None):
        self.source_model = source_model
    
    def set_values(self, source):
        self.view.name.setText(source.Name)
        self.view.X.setValue(source.Position[0])
        self.view.Y.setValue(source.Position[1])
        self.view.number_of_exams.setValue(source.number_of_exams)
        self.view.kVp.setCurrentIndex(self.kVp.findText(str(int(source.kvp))))
        self.DAP.setValue(source.dap)

    def get_source_object(self):
        dct = {
            labels.NAME: self.view.name.text(),
            labels.POSITION: self.view.get_position(),
            labels.NUMBER_OF_EXAMS: self.view.number_of_exams.value(),
            labels.KVP: int(self.view.kVp.currentText()),
            labels.DAP: self.view.DAP.value(),
        }
        return SourceXray.from_dict(dct)
        


        

class EditSourceCTController():
    def set_values(self, source):
        self.name.setText(source.Name)
        self.X.setValue(source.Position[0])
        self.Y.setValue(source.Position[1])
        self.quantity_input.setValue(source.Quantity)
        self.kVp.setCurrentIndex(self.kVp.findText(str(int(source.kVp))))
        self.BodyPart.setCurrentIndex(self.BodyPart.findText(source.BodyPart))
        self.DLP.setValue(source.DLP)

    def get_source_object(self):
        dct = {
            labels.NAME: self.view.name.text(),
            labels.POSITION: self.view.get_position(),
            labels.NUMBER_OF_EXAMS: self.view.number_of_exams.value(),
            labels.KVP: int(self.view.kVp.currentText()),
            labels.BODY_PART: self.view.BodyPart.currentText(),
            labels.DLP: self.view.DLP.value(),
        }
        return SourceCT.from_dict(dct)
    



    

class EditPixelSizeController():
    PreviewCoords = pyqtSignal(list)
     
    triggerShowlayout = pyqtSignal()
    def __init__(self, floor_plan_model):
        self.floor_plan_model = floor_plan_model
        self.pixellength = 0
        self.SelectMode.clicked.connect(self.toggleFreeselection)
        self.length_input.valueChanged.connect(self.value_change)
        self.X1.valueChanged.connect(self.value_change)
        self.X2.valueChanged.connect(self.value_change)
        self.Y1.valueChanged.connect(self.value_change)
        self.Y2.valueChanged.connect(self.value_change)
        self.view.vertice1_button.clicked.connect(lambda: self.set_focus(1))
        self.view.vertice2_button.clicked.connect(lambda: self.set_focus(2))
        
        self.scale_input.setText(str(self.floor_plan_model.pixel_size_cm))
        
        self.scale_input_button.clicked.connect(self.toggle_scale_input)
        self.view.edit_btn.clicked.connect(self.edit_pixelsize)
        self.view.edit_btn.clicked.connect(self.triggerShowlayout.emit)
        
    def value_change(self):
        delta_x = abs(self.X1.value() - self.X2.value())
        delta_y = abs(self.Y1.value() - self.Y2.value())
        if self.editPixelSizeCheck:
            if self.freeselection:
                c = delta_x^2 + delta_y^2
                self.pixellength = math.sqrt(c)
                self.PreviewCoords.emit([[self.X1.value(), self.Y1.value()], [self.X2.value(), self.Y2.value()]])
            else:
                if delta_x >= delta_y:
                    self.pixellength = delta_x / self.layout.pixelsize_cm
                    self.PreviewCoords.emit([[self.X1.value(), self.Y1.value()], [self.X2.value(), self.Y1.value()]])
                if delta_y > delta_x:
                    self.pixellength = delta_y / self.layout.pixelsize_cm
                    self.PreviewCoords.emit([[self.X1.value(), self.Y1.value()], [self.X1.value(), self.Y2.value()]])

            if self.length_input.value() > 0 and self.pixellength != 0:
                pixelsize = self.length_input.value() / self.pixellength
                self.scale_input.setText(str(pixelsize))
                    
       
    def toggleFreeselection(self):
        self.freeselection ^= True # !!!!

    def edit_pixelsize(self):
        self.layout.pixelsize_cm = float(self.scale_input.text())
        self.close()
        self.editPixelSizeCheck = False

    def toggle_scale_input(self):
        self.scale_input.setEnabled(self.scale_input_button.isChecked())
             
                 



class EditShieldingController():
    def __init__(self,  view, index, shielding, shielding_model):
        self.view = view
        self.index = index
        self.shielding = shielding
        self.shielding_model = shielding_model
        self.clrPicker.clicked.connect(self.on_click)
        self.cb_input.setCurrentText(shielding.Materials[0][0].Name)
        self.mat_1_input.setValue(shielding.Materials[0][1])
        
        self.ColorBox.setText(shielding.Color)
        self.lineWidth.setValue(shielding.Linewidth)
        if len(shielding.Materials) > 1:
            self.cb_2_input.setCurrentText(shielding.Materials[1][0].Name)

        if len(shielding.Materials) > 1:
            self.mat_2_input.setValue(shielding.Materials[1][1])
            
        self.edit.clicked.connect(self.edit_shielding)
        self.delete.clicked.connect(self.delete_shielding)
    
    def delete_shielding(self):
        del self.layout.Shieldings[self.index]
        self.close()        
        
    def edit_shielding(self):
        mat_1 = self.view.cb_input.currentText()
        mat_1_width = self.view.mat_1_input.value()
        mat_2 = self.view.cb_2_input.currentText()
        mat_2_width = self.view.mat_2_input.value()
        
        shieldingName = mat_1 + str(mat_1_width)
        
        shieldingColor = self.view.ColorBox.text()
        line_width = self.view.lineWidth.value()
        
        materials = [[mat_1, mat_1_width]]
        
        if mat_2:
            materials += [mat_2, mat_2_width]
            shieldingName += '_' + mat_2 + str(mat_2_width)

        shielding_dict = {
            labels.NAME: shieldingName,
            labels.COLOR: shieldingColor,
            labels.LINEWIDTH: line_width,
            labels.MATERIALS: materials}
           
        shielding = Shielding.from_dict(shielding_dict)
        self.shielding_model[self.index] = shielding
        self.close()
        



        

    


class EdtiWallController:
    done = pyqtSignal()
    def __init__(self, model_walls, model_shieldings, parent=None):
        self.model_walls = model_walls
        self.model_shieldings = model_shieldings
        self.updateShieldings()
        self.view.vertice1_button.clicked.connect(lambda: self.set_focus(1))
        self.view.vertice2_button.clicked.connect(lambda: self.set_focus(2))
        self.view.apply_btn.clicked.connect(self.create_wall)
   
    def create_wall(self):
        shielding = self.shielding_input.currentText()
        vertices = [[self.X1.value(), self.Y1.value()], [self.X2.value(), self.Y2.value()]]

        wall_dict = {
            labels.SHIELDING: shielding,
            labels.VERTICES: vertices
        }
        new_wall = Wall.from_dict(wall_dict)
        self.model_walls.append(new_wall)
        self.done.emit()
    def set_focus(self, focus):
        self.current_focus = focus
        
        
    def updateShieldings(self):
        self.view.shielding_input.clear()
        for shielding in self.model_shieldings:
            self.shielding_input.addItem(shielding.name)
            pixmap = QPixmap(100, 100)
            pixmap.fill(QColor(shielding.Color))
            icon = QIcon(pixmap)
            self.view.shielding_input.setItemIcon(self.view.shielding_input.findText(shielding.Name), icon)

        self.shielding_input.setCurrentIndex(-1)
    
        
        

    
class EditCriticalPointController:
    done = pyqtSignal()
    
    def __init__(self, criticial_point_model=None, view=None):
        self.view.applyBtn.clicked.connect(self.create_critical_point)
        self.criticical_point_model = criticial_point_model
        self.view = view
    
        
    def create_critical_point(self):
        critical_point_dict = {
            labels.NAME: self.name_input.text(),
            labels.OCCUPANCY_FACTOR: self.occupancy_factor_input.value(),
            labels.POSITION: [self.X.value(), self.Y.value()]
        }

        new_critical_point = CriticalPoint.from_dict(critical_point_dict)
        
        self.critical_point_model.append(new_critical_point)
        self.done.emit()
        self.view.name_input.clear()
        self.view.occupancy_factor_input.clear()
        
        




    





class EditSourceNMController():
    def __init__(self, model, view):
        self.model = model
        self.view = view
    
        
        self.isotope_input.currentIndexChanged.connect(self.on_selection)
        self.decay_correction.stateChanged.connect(self.on_selection)
        self.biological_decay.stateChanged.connect(self.on_selection)

    def on_selection(self):
        """
        Callback when selection is made: ensure states of all widgets are consistent
        """
        isotope = CONSTANTS.isotopes[self.view.isotope_input.currentText()]
        self.view.isotope_halflife_value.setText(str(isotope.half_life))

        for i in range(self.view.selfshielding_input.count()):
            # Enable/disable self shielding options for this isotope
            enabled = self.view.selfshielding_input.itemText(i) in isotope.self_shielding_options
            
            self.view.selfshielding_input.model().item(i).setEnabled(enabled)

            
        self.view.isotope_halflife_label.setEnabled(self.view.decay_correction.isChecked())
        self.view.isotope_halflife_value.setEnabled(self.view.decay_correction.isChecked())

        self.view.biological_decay.setEnabled(self.view.decay_correction.isChecked())
        self.view.biological_halflife_label.setEnabled(self.view.biological_decay.isChecked() and self.view.decay_correction.isChecked())
        self.view.biological_halflife_value.setEnabled(self.view.biological_decay.isChecked() and self.view.decay_correction.isChecked())
        
        
    
    
    def clear_values(self):
        self.view.name.clear()
        self.view.number_of_exams.clear()
        self.view.activity.clear()
        self.view.isotope_input.setCurrentIndex(0)
        self.view.selfshielding_input.setCurrentIndex(0)
        self.view.exposure_duration.clear()
        self.view.decay_correction.setChecked(True)
        self.view.biological_decay.setChecked(False)
        self.view.biological_halflife_value.setValue(24)
        self.view.X.clear()
        self.view.Y.clear()

    def set_values(self, source):
        self.view.name.setText(source.name)
        self.view.number_of_exams.setValue(source.number_of_exams)
        self.view.activity.setValue(source.activity)
        self.view.isotope_input.setCurrentIndex(self.view.isotope_input.findText(source.isotope.name))
        self.view.selfshielding_input.setCurrentIndex(self.view.selfshielding_input.findText(source.self_shielding))
        self.view.exposure_duration.setValue(source.duration)
        self.view.decay_correction.setChecked(source.apply_decay_correction)
        self.view.biological_decay.setChecked(source.apply_biological_decay)
        self.view.biological_halflife_value.setValue(source.biological_halflife_hours)
        self.view.X.setValue(source.position[0])
        self.view.Y.setValue(source.position[1])
        
    def get_source_object(self):

        dct = {
            labels.NAME: self.view.name.text(),
            labels.DURATION: self.view.exposure_duration.value(),
            labels.ACTIVITY: self.view.activity.value(),
            labels.ISOTOPE: self.view.isotope_input.currentText(),
            labels.SELF_SHIELDING: self.view.selfshielding_input.currentText(),
            labels.NUMBER_OF_EXAMS: self.view.quantity_input.value(),
            labels.APPLY_DECAY_CORRECTION: self.view.decay_correction.isChecked(),
            labels.APPLY_BIOLOGICAL_DECAY: self.view.biological_decay.isChecked(),
            labels.BIOLOGICAL_HALFLIFE: self.view.biological_halflife_value.value(),
            labels.POSITION: self.view.get_position()
        }
        return SourceNM.from_dict(dct)
    
    


    



class EditSourceCreationWidgetController:
    done = pyqtSignal()
    def __init__(self, model, sourcetype):
        self.model = model
        self.sourcetype = sourcetype
        
class EditSourceController():
    def __init__(self):
        self.view.source_widget.clear_values()
        self.view.saveBtn.clicked.connect(self.saveBtn_callback)
        self.view.cancelBtn.clicked.connect(self.cancelBtn_callback)
        self.source_widget.clear_values()
        
    def saveBtn_callback(self):
        raise NotImplementedError()
        new_source = self.view.source_widget.get_source_object()
        self.model_layout.Sources.append(new_source)
        self.done.emit()
        self.source_widget.clear_values()

    def cancelBtn_callback(self):
        self.source_widget.clear_values()
        
        

        
        


        
            # elif sourcetype == "CT":
                
            #     self.source_widget = CTSourceWidget()
            # elif sourcetype == "Xray":
            #     self.source_widget = XraySourceWidget()

        

        

       


    
        
        

class SourceManagerController():
    state_changed = pyqtSignal()
    def __init__(self, model, view, coords_signal):
        self.model = model
        self.view = view
        self.coords_signal = coords_signal
        
        self.view.duplicateBtn.clicked.connect(self.duplicateBtn_callback)
        self.editBtn.clicked.connect(self.editBtn_callback)
        
        self.deleteBtn.clicked.connect(self.deleteBtn_callback)
        
        self.update_source_list()
        
        
        
    def editBtn_callback(self):
        raise  NotImplementedError()
        # index = self.source_list.currentRow()
        # if index >= 0:
        #     source = self.model_layout.Sources[index]

        #     window = SourceEditWidget(self.model_layout, source, parent=self.parent)
        #     self.coords_signal.connect(window.source_widget.set_position)
        #     window.finished.connect(window.deleteLater)
        #     window.finished.connect(self.update)
        #     window.show()

    def duplicateBtn_callback(self):
        raise NotImplementedError()
        # index = self.source_list.currentRow()
        # if index >= 0:
        #     new_source = copy.copy( self.model_layout.Sources[index] )
        #     self.model_layout.Sources.insert(index+1, new_source)
        #     self.update()

    def deleteBtn_callback(self):
        raise NotImplementedError()
        # index = self.source_list.currentRow()
        # if index >= 0:
        #     del self.model_layout.Sources[index]
        #     self.update()

    def update_source_list(self):
        self.view.source_list.clear()
        for i, source in enumerate(self.model):
            self.view.source_list.addItem(f"{i+1}: {source.Name}")
            
    def update(self):
        self.update_source_list()
        self.state_changed.emit()
        
 

    

    

    

