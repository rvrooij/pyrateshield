from pyrateshield.floorplan_and_dosemap import MeasuredGeometry, Geometry
from pyrateshield.model_items import Shielding, Wall
from pyrateshield.gui.graphics_items import PixelSizeLine
from pyrateshield import labels
from pyrateshield.constants import CONSTANTS

class EditModelItemsController():
    model = None
    _parent = None
    def __init__(self, model=None, view=None, parent=None):
       
        self._parent = parent
        self.view = view
        self.set_model(model)
        
        self.set_callbacks()
        
                
    def parent(self):
        return self._parent

    def set_callbacks(self):
        if self.view.list is not None:
            self.view.list.currentIndexChanged.connect(self.list_selection)
        self.view.valueChanged.connect(self.value_changed)
        if hasattr(self.view, 'new_button'):            
            self.view.new_button.clicked.connect(self.new)
        if hasattr(self.view, 'delete_button'):
            self.view.delete_button.clicked.connect(self.delete)
        self.parent().view.focusSet.connect(self.focus_set)
        
    def focus_set(self, label):
        if label == self.model.item_class.label:
            self.refresh()
    
    def refresh(self):
        if self.view.list is not None:
            index = self.view.list.currentIndex()
            self.list_selection(index)
            
    
    def value_changed(self, label, value):      
        item = self.item_in_view()
        if item is not None:
            item.update_by_dict({label: value})
    
    def list_selection(self, index):             
   
        item = self.model.itemAtIndex(index)
        self.item_to_view(item)

    def item_in_view(self):
        return self.model.itemByName(self.view.list.currentText())
        
    def item_to_view(self, item):
        if item is None:            
            self.view.clear()
        elif self.view.list is not None:
            
            if self.view.list.currentText() != item.name:
                
                self.view.list.setCurrentText(item.name)
            else:
                
                # use silent so no changes to the model are picked up by the signaling
                self.view.setValues(item.to_dict(), silent=True)  
        elif isinstance(item, Wall):
            self.view.setValues(item.to_dict(), silent=True)  
            
        
        
        if item is not None and not isinstance(item, Wall):
            graphics = self.parent().graphics()
            pixel_item = graphics.pixel_item_for_model_item(item)
            
            graphics.scene().silentSelectPixelItem(pixel_item, 
                                                   deselect_others=True)
                

        self.view.setEnabled(len(self.model) > 0)

    def delete(self):
        item = self.item_in_view()
        self.model.deleteItem(item)
   
            
    def new(self):
        item = self.item_in_view()
        new_item = self.model.item_class.from_dict(item.to_dict())
        new_item.name = self.model.item_class.default_name

        self.model.addItem(new_item)
        self.view.list.setCurrentText(new_item.name)
        
    def disconnect_model(self):        
        if self.model is not None:
            self.model.dataChanged.disconnect()
                     
    def set_model(self, model):  
        self.model = model
        if self.view.list is not None:
            self.view.list.setModel(self.model)
            
        # if len(self.model) > 0:
        #     self.item_to_view(self.model[0])
            
        self.model.dataChanged.connect(self.item_updated)
        self.model.rowsRemoved.connect(self.item_deleted)
        self.model.rowsInserted.connect(self.item_added)
        

    def item_deleted(self, index, **kwargs):
   
        if len(self.model) == 0:            
            self.view.clear()
            self.view.setEnabled(False)
        else:
            row = index.row()
            if row >= len(self.model):
                row -= 1
            self.item_to_view(self.model.itemAtIndex(row))
    
    def item_added(self, index, **kwargs):
        self.index = index
        self.view.setEnabled(True)
        item = self.model.itemAtIndex(index)
        self.item_to_view(item)
        
        
    def item_updated(self, index, _=None):        
        item = self.model.itemAtIndex(index)
        self.item_to_view(item)
       
        
            

class EditSourcesNMController(EditModelItemsController):
    def clearances(self):
        return self.model.parent().clearances
    
    def item_to_view(self, item):
        super().item_to_view(item)
        if self.parent() is None or item is None: return
        self.parent().controllers[labels.CLEARANCE].set_item_by_name(item.clearance)
       
    
    def set_model(self, model):
        super().set_model(model)
        self.view.clearance_list.setModel(self.clearances())
        
class EditWallsController(EditModelItemsController):
    def disconnect_model(self):
        super().disconnect_model()
        if self.model is not None:
            self.model.layoutChanged.disconnect()
            
    def set_callbacks(self):
        super().set_callbacks()
        self.view.scroll_widget.valueChanged.connect(self.sliderMoved)
        
    def sliderMoved(self, index):
        item = self.model.itemAtIndex(index)
        self.item_to_view(item)
        pixel_item = self.parent().graphics().pixel_item_for_model_item(item)
        if pixel_item is not None:
            self.parent().graphics().scene().silentSelectPixelItem(pixel_item.marker1)
            self.parent().graphics().scene().silentSelectPixelItem(pixel_item.marker1, deselect_others=False)
            
        
        
        
    def refresh(self):
        index = self.view.scroll_widget.value()
        item = self.model.itemAtIndex(index)
        self.item_to_view(item)
    
    def set_model(self, model):        
        super().set_model(model)
        self.view.shielding_list.setModel(self.shieldings())
        self.model.layoutChanged.connect(self.setLayout)
        self.setSliderSize()
        
    def setLayout(self, _=None):
        self.setSliderSize()
        
    def setSliderSize(self):
        self.view.scroll_widget.setMinimum(0)
        self.view.scroll_widget.setMaximum(self.model.rowCount(0)-1)
    
    def shieldings(self):
        return self.model.parent().shieldings
    
    def item_in_view(self):
        index = self.view.scroll_widget.sliderPosition()
        return self.model.itemAtIndex(index)
    
    def item_to_view(self, item):
 
        super().item_to_view(item)
        if item is None: return
        self.view.scroll_widget.setSliderPosition(self.model.indexForItem(item).row())
        if self.parent() is None: return
        self.parent().controllers[labels.SHIELDINGS].set_item_by_name(item.shielding)
       
      
        
    # def set_callbacks(self):
    #     super().set_callbacks()
    #     self.view.scroll_widget.valueChanged.connect(self.list_selection)
  
class EditMaterialsController(EditModelItemsController):
    def set_callbacks(self):
        super().set_callbacks()
        self.view.new_button.clicked.connect(self.new)
        
    def edit_allowed(self, item):
        return item is not None and item.name != labels.EMPTY_MATERIAL and item.name not in CONSTANTS.base_materials
    
    def disconnect_model(self):
        super().disconnect_model()
        if self.model is not None:
            self.model.nameChanged.disconnect()
            
    def delete_allowed(self, item):
        return item is not None\
            and item not in self.model.items_in_use()\
                and item.name != labels.EMPTY_MATERIAL
    
    def set_model(self, model):        
        super().set_model(model)
        self.model.nameChanged.connect(self.name_changed)
    
    def name_changed(self, old_name, new_name):
        for shielding in self.model.parent().shieldings:
            if shielding.materials[0][0] == old_name:
                shielding.materials[0][0] = new_name
            elif len(shielding.materials) > 1: 
                if shielding.materials[1][0] == old_name:
                    shielding.materials[1][0] = new_name
                    
    def item_to_view(self, item):
        super().item_to_view(item)
        self.view.delete_button.setEnabled(self.delete_allowed(item))
        self.view.setEnabled(self.edit_allowed(item))
            
        
class EditClearancesController(EditModelItemsController):

    def disconnect_model(self):
        super().disconnect_model()
        if self.model is not None:
            self.model.nameChanged.disconnect()
            
    def set_model(self, model):
        
        super().set_model(model)
        self.model.nameChanged.connect(self.name_changed)
        
    def name_changed(self, old_name, new_name):
        for source in self.model.parent().sources_nm:
            if source.clearance == old_name:
                source.clearance = new_name
                
    def edit_allowed(self, item):
        return item is not None and item.name != labels.EMPTY_CLEARANCE
                
    def delete_allowed(self, item):
        return item is not None\
            and item not in self.model.items_in_use()\
                and item.name != labels.EMPTY_CLEARANCE
                
    def set_item_by_name(self, name):
        if name in self.model.itemNames():
            self.view.list.setCurrentText(name)
                
    def item_to_view(self, item):      
        super().item_to_view(item)                  
        self.view.delete_button.setEnabled(self.delete_allowed(item))
        self.view.setEnabled(self.edit_allowed(item))
        
                
class EditShieldingsController(EditModelItemsController):
    def set_callbacks(self):
        super().set_callbacks()
        self.view.new_button.clicked.connect(self.new)
        
    def edit_allowed(self, item):
        return item is not None and item.name != labels.EMPTY_SHIELDING
    
    def disconnect_model(self):
        super().disconnect_model()
        if self.model is not None:
            self.model.nameChanged.disconnect()
    
    def delete_allowed(self, item):
        return item is not None\
            and item not in self.model.items_in_use()\
                and item.name != labels.EMPTY_SHIELDING
                
            
    def set_item_by_name(self, name):
        if name in self.model.itemNames():
            self.view.list.setCurrentText(name)
    
    def set_model(self, model):
        
            
        super().set_model(model)
       
        materials = self.model.parent().materials
        self.view.materials.material1_list.setModel(materials)
        self.view.materials.material2_list.setModel(materials)
        self.model.nameChanged.connect(self.name_changed)
        
    def name_changed(self, old_name, new_name):        
        for wall in self.model.parent().walls:
            if wall.shielding == old_name:
                wall.shielding = new_name
                
    def item_to_view(self, item):  
        super().item_to_view(item)          
        self.view.delete_button.setEnabled(self.delete_allowed(item))
        self.view.setEnabled(self.edit_allowed(item))
        
            
                


class EditPixelSizeController():
    model = None
    _measured_geometry = None
    _fixed_geometry = None
    _line = None
    def __init__(self, model=None, view=None, parent=None):
        self.model = model 
        self.view = view
        self.parent = parent
        self.set_callbacks()
        
    def line(self):
        if isinstance(self.geometry(), MeasuredGeometry):
            if self._line is None:
                self._line = PixelSizeLine(self.geometry())                
            return self._line
        else:
            return None
    
    def showLine(self):
        if self.line() is not None:
            if self.line() not in self.graphics().scene().pixelItems():
                self.graphics().scene().addItem(self.line())
                
                for item in self.graphics().scene().pixelItems():
                    item.setVisible(item is self.line())
        else:
            self.removeLine()
    
    def removeLine(self):
        if self._line in self.graphics().scene().pixelItems():
            self.graphics().scene().removeItem(self._line)
        
    def view_geometry_type_changed(self):
        self.showLine()
            
            
    def value_changed(self, label, value):
        if label == labels.GEOMETRY:
            self.view_geometry_type_changed()
        elif label == labels.REAL_WORLD_DISTANCE_CM:
            self.measuredGeometry().distance_cm = value
        elif label == labels.PIXEL_SIZE_CM:            
            self.fixedGeometry().pixel_size_cm = value
        elif label == labels.VERTICES_PIXELS:
            self.measuredGeometry().vertices_pixels = value
            
    def set_callbacks(self):        
        self.view.measure_button.clicked.connect(self.measure_in_view)
        self.view.confirm_button.clicked.connect(self.confirm)
        self.view.valueChanged.connect(self.value_changed)
       
        
        self.parent.view.focusSet.connect(self.focus_set)
    
    def disconnect_model(self):
        self._measured_geometry = None
        self._fixed_geometry = None
    
    def set_model(self, model):
        self.model = model

    def confirm(self):
        self.model.geometry = self.geometry_in_view()
        self._measured_geometry = None
        self._fixed_geometry = None
            
    def graphics(self):
        return self.parent.graphics()
    
    def geometry(self):
        if self.view.choose_fixed.isChecked():
            return self.fixedGeometry()
        else:
            return self.measuredGeometry()
                        
    def geometry_in_view(self):
        values = self.view.values()
      
        if self.view.choose_fixed.isChecked():
            geometry = Geometry(pixel_size_cm=values[labels.PIXEL_SIZE_CM])
        elif self.view.choose_measured.isChecked():
            if values[labels.REAL_WORLD_DISTANCE_CM] == 0:
                values[labels.REAL_WORLD_DISTANCE_CM] = 1
            geometry = MeasuredGeometry(vertices_pixels=values[labels.VERTICES_PIXELS],
                                        distance_cm=values[labels.REAL_WORLD_DISTANCE_CM])
        return geometry
    
    def geometry_updated(self, event_data):
       
        src, label, old_value, value = event_data
        self.view.setValue(label, value)
        if isinstance(self.geometry(), MeasuredGeometry):
            self.view.setValue(labels.PIXEL_SIZE_CM, self.geometry().pixel_size_cm)
        

    def item_to_view(self, item):   
        if item is not None:
            self.view.setValues(item.to_dict(), silent=True)
        if self.line() is not None:
            self.line().updateLine()

    def measuredGeometry(self):
        if self._measured_geometry is None:
            if isinstance(self.model.geometry, MeasuredGeometry):
                geometry = MeasuredGeometry.from_dict(self.model.geometry.to_dict())
                self._measured_geometry = geometry
            else:
                self._measured_geometry = MeasuredGeometry()
            self._measured_geometry.update_event.connect(self.geometry_updated)
        return self._measured_geometry
    
    def fixedGeometry(self):
        if self._fixed_geometry is None:
            if not isinstance(self.model.geometry, MeasuredGeometry):
                geometry = Geometry.from_dict(self.model.geometry.to_dict())
                self._fixed_geometry = geometry
            else:
                self._fixed_geometry = Geometry()
            self._fixed_geometry.update_event.connect(self.geometry_updated)
        return self._fixed_geometry
    
    
    def focus_set(self, label):    
        if label == labels.PIXEL_SIZE_CM:
            self.graphics().scene().setVisiblePixelItems(False)
            self.item_to_view(self.model.geometry)
            self.view_geometry_type_changed()
            self.parent.view.toolbar.setEnabled(False)
            self.parent.view.result_container.setTabEnabled(1, False)
            self.showLine()
        else:
            self.graphics().scene().setVisiblePixelItems(True)
            #self.graphics().pixelSizeLine().setVisible(False)
            self.parent.view.toolbar.setEnabled(True)
            self.parent.view.result_container.setTabEnabled(1, True)
            self._measured_geometry = None
            self._fixed_geometry = None
            self.removeLine()
            
        
              
    def measure_in_view(self):    
        
        def start(event):     
            pos = self.graphics().mapToScene(event.pos())
            vertices_pixels = [[pos.x(), pos.y()], [pos.x(), pos.y()]]           
            self.measuredGeometry().vertices_pixels = vertices_pixels
            self.line().updateLine()
            # self.graphics().mouse._point_setter = self.graphics().pixelSizeLine().setP2
            
        def end(pos):
            self.graphics().leftMouseClick.disconnect()
            self.graphics().mouseRelease.disconnect()
     
                        
        self.graphics().leftMouseClick.connect(start)
        self.graphics().mouseRelease.connect(end)
        
        
            
        
        
        
        
    

        