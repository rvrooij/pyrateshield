from pyrateshield.floorplan_and_dosemap import MeasuredGeometry, Geometry
from pyrateshield.model_items import Shielding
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
       
      
        
    def set_callbacks(self):
        super().set_callbacks()
        self.view.scroll_widget.valueChanged.connect(self.list_selection)
  
class EditMaterialsController(EditModelItemsController):
    def set_callbacks(self):
        super().set_callbacks()
        self.view.new_button.clicked.connect(self.new)
    
    def disconnect_model(self):
        super().disconnect_model()
        if self.model is not None:
            self.model.nameChanged.disconnect()
    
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
        if item is None: return
        shieldings = self.model.parent().shieldings
        materials = []
        for shielding in shieldings:
            materials += [shielding.materials[0][0]]
            if len(shielding.materials) > 1:
                materials += [shielding.materials[1][0]]
        
        delete_allowed = item.name not in materials and item.name != labels.EMPTY_MATERIAL
        if item.name not in CONSTANTS.base_materials:
            self.view.delete_button.setEnabled(delete_allowed)
        
            
        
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
                
    def set_item_by_name(self, name):
        if name in self.model.itemNames():
            self.view.list.setCurrentText(name)
                
    def item_to_view(self, item):      
        super().item_to_view(item)          
        if item is None: return
        sources_nm = self.model.parent().sources_nm
        clearances = [src.clearance for src in sources_nm]
        
        delete_allowed = item.name not in clearances and item != labels.EMPTY_CLEARANCE
        self.view.delete_button.setEnabled(delete_allowed)
        
                
class EditShieldingsController(EditModelItemsController):
    def set_callbacks(self):
        super().set_callbacks()
        self.view.new_button.clicked.connect(self.new)
    
    def disconnect_model(self):
        super().disconnect_model()
        if self.model is not None:
            self.model.nameChanged.disconnect()
            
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
        if item is None: return                  
        walls = self.model.parent().walls
        shieldings = [wall.shielding for wall in walls]
        
        delete_allowed = item.name not in shieldings and item.name != labels.EMPTY_SHIELDING
        self.view.delete_button.setEnabled(delete_allowed)
        
            
                


class EditPixelSizeController():
    model = None
    _measured_geometry = None
    _fixed_geometry = None
 
    def __init__(self, model=None, view=None, parent=None):
        self.model = model 
        self.view = view
        self.parent = parent
        self.set_callbacks()
    
    def disconnect_model(self):
        self._measured_geometry = None
        self._fixed_geometry = None
    
    def set_model(self, model):
        self.model = model
        
        
    
    def confirm(self):
        self.model.geometry = self.geometry_in_view()
        self._cached_geometry = None
            
    def graphics(self):
        return self.parent.graphics_controller
    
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
    
    def geometry_to_view(self, event_data=None, geometry=None):
        
        if geometry is None:
            geometry = self.geometry()
        self.view.setValues(geometry.to_dict(), silent=True)
        
    def value_changed(self, label, value):
        if label == labels.GEOMETRY:

            self.view_geometry_type_changed()
        elif label == labels.REAL_WORLD_DISTANCE_CM:
            self.measuredGeometry().distance_cm = value
        elif label == labels.PIXEL_SIZE_CM:            
            self.fixedGeometry().pixel_size_cm = value
        elif label == labels.VERTICES_PIXELS:
            self.measuredGeometry().vertices_pixels = value
  

    def view_geometry_type_changed(self):
        if isinstance(self.geometry_in_view(), MeasuredGeometry):
           
            self.graphics().pixelSizeLine().setVisible(True)
        else:
       
            self.graphics().pixelSizeLine().setVisible(False)
                 
    def update_vertices(self, value):
        self.measuredGeometry().vertices_pixels = value
                
    def set_callbacks(self):        
        self.view.measure_button.clicked.connect(self.measure_in_view)
  
        self.view.confirm_button.clicked.connect(self.confirm)
        self.view.valueChanged.connect(self.value_changed)
        
        
        self.parent.view.focusSet.connect(self.focus_set)
        self.measuredGeometry().update_event.connect(self.geometry_to_view)
        self.fixedGeometry().update_event.connect(self.geometry_to_view)
               
    def measuredGeometry(self):
        if self._measured_geometry is None:
            if isinstance(self.model.geometry, MeasuredGeometry):
                geometry = MeasuredGeometry.from_dict(self.model.geometry.to_dict())
                self._measured_geometry = geometry
            else:
                self._measured_geometry = MeasuredGeometry()
        return self._measured_geometry
    
    def fixedGeometry(self):
        if self._fixed_geometry is None:
            if not isinstance(self.model.geometry, MeasuredGeometry):
                geometry = Geometry.from_dict(self.model.geometry.to_dict())
                self._fixed_geometry = geometry
            else:
                self._fixed_geometry = Geometry()
        return self._fixed_geometry
    
    
    def focus_set(self, label):    
        if label == labels.PIXEL_SIZE_CM:
            self.graphics().view.setVisiblePixelItems(False)
            self.geometry_to_view(geometry=self.model.geometry)
            self.view_geometry_type_changed()
            self.graphics().view.toolbar.setEnabled(False)
            self.parent.view.result_container.setTabEnabled(1, False)
        else:
            self.graphics().view.setVisiblePixelItems(True)
            self.graphics().pixelSizeLine().setVisible(False)
            self.graphics().view.toolbar.setEnabled(True)
            self.parent.view.result_container.setTabEnabled(1, True)
        
              
    def measure_in_view(self):    
        
        def start(pos):            
            vertices_pixels = [[pos.x(), pos.y()], [pos.x(), pos.y()]]           
            self.measuredGeometry().vertices_pixels = vertices_pixels
            self.graphics().pixelSizeLine().setLineModel(self.measuredGeometry())
            self.graphics().mouse._point_setter = self.graphics().pixelSizeLine().setP2
            
        def end(pos):
            self.graphics().mouse.mousePressed.disconnect()
            self.graphics().mouse.mouseReleased.disconnect()
     
                        
        self.graphics().mouse.mousePressed.connect(start)
        self.graphics().mouse.mouseReleased.connect(end)
        
        
            
        
        
        
        
    

        