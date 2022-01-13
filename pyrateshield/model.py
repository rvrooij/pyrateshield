import os
import zipfile
import io
import yaml
import pickle
import copy
import imageio

from pyrateshield.constants import CONSTANTS
from pyrateshield.modelitem import ModelItem
from pyrateshield import model_items
from pyrateshield.floorplan_and_dosemap import Dosemap, Floorplan, DosemapStyle
from pyrateshield import labels, Observable, GLOBAL_LOG_LEVEL
from collections.abc import MutableSequence


LOG_LEVEL = GLOBAL_LOG_LEVEL
LOG_LEVEL = 10

class ModelItemSequence(MutableSequence, Observable):
    # Sequence for Walls
    #
    # Sequence emulates a list. Items can be appended, inserted or set.
    # 
    # Sequences contain classes derived from ModelItem
    # Each model item can trigger an 'event_update'. THese events are 
    # catched by the sequence and resend as an 'event_update_item' by the
    # sequence. THe GUI only needs to connect to the sequence to receive all
    # events form each ModelItem.
    #
    # In Addition 'event_remove_item' will be emmitted when a ModelItem is 
    # removed. 'event_will_remove_item' just prior to removal.
    #'event_add_item' is emmitted when a new model item is added to the 
    # sequence.

    
    EVENT_REMOVE_ITEM       = 'event_remove_item'
    EVENT_WILL_REMOVE_ITEM  = 'event_will_remove_item' 
    EVENT_ADD_ITEM          = 'event_add_item'
    EVENT_UPDATE_ITEM       = 'event_update_item'
    
    def __init__(self, items=None, item_class=None):
       
        
        if items is None:
            items = []
        
        self.items = items
        
        MutableSequence.__init__(self)
        Observable.__init__(self, log_level=LOG_LEVEL)
        
        # Each container has a item_clas property which holds the
        # class of the type of ModelItem that is gathered in the sequence.
        # self.item_class() will return a new instance of the exact ModelItem
        # class.
        
        self.item_class = item_class

        for item in items:
            self.connect_to_item(item)

    # nice commandline output for easy debugging    
    def __str__(self):
        return yaml.dump(list(self))
    
    def __repr__(self):
        return self.__str__()
        
    # implementation of necessary abstract methods of MutableSequence
    # ---------------------------------------------------------------
    def __len__(self):
        return len(self.items)
                
    # def __add__(self, other):        
    #     for item in other:
    #         self.append(item)
    #     return self
    
    # def __radd__(self, other):
    #     return self.__add__(other)
            
    def __getitem__(self, index):
        return self.items[index]

    def __setitem__(self, index, item):
        # if item in self: # all items must be unique
        #     raise IndexError()
        if not isinstance(item, self.item_class):
            raise TypeError(f'Item must be type {self.item_class.__name__}')
        
        self[index].disconnect(id(self))
        self.items[index] = item        
        self.connect_to_item(self[index])
    
    def __delitem__(self, index):        
        item = self[index]
        self.emit(self.EVENT_WILL_REMOVE_ITEM, item)
        
        item.disconnect(id(self))
        
        del self.items[index]

        self.emit(self.EVENT_REMOVE_ITEM, (index, item))
    
    def insert(self, index, item):
        # if item in self: # all items must be unique
        #     raise IndexError()
        if not isinstance(item, self.item_class):
            raise TypeError(f'Item must be type {self.item_class.__name__}')
            
        self.items.insert(index, item)
        self.connect_to_item(item)
        self.emit(self.EVENT_ADD_ITEM, item)
    #-----------------------------------------------------------------

    # methods for handling events
    def emit_update(self, event_data):
        # EVENT_UPDATE_ITEM is always emitted when a model item in the
        # sequence emits 'event_update'
        self.emit(self.EVENT_UPDATE_ITEM, event_data=event_data)
    
    def connect_to_item(self, item):
        # Connect to events of a ModelItem
        
        # mutable sequence is not hashable and cannot be used as a key in 
        # dictionary that maps the callbacks. Therefore use id which is unique
        item.connect(id(self), item.EVENT_UPDATE, self.emit_update)
        item.connect(id(self), item.EVENT_DELETE, self.delete_callback)
        
    def delete_callback(self, model_item):
        # A model item can be deleted by the del command. If a model item
        # will be deleted it will also be removed from the sequence
        if model_item not in self:
            pass
            # already taken care of
        else:
            # remove item from self and generate events for gui
            self.remove(model_item)

    def add_new_item(self, **kwargs): 
        # used by gui
        new_item = self.item_class(**kwargs)
        
        # note append will trigger insert and the insert method takes
        # care of connectint to the new model item
        self.append(new_item)
        
        return new_item
    
class NamedModelItemSequence(ModelItemSequence):    
    # Sequence for SourceNM, SourceXray, SourceCT, CriticalPoint
    #
    # The name attribute is somewhat special. The name attribute should be
    # unique for all items in the sequence. This object will call the
    # force_unique_name method on a item each time a ModelItem is added tot the 
    # sequence with a duplicate name
    
    def __setitem__(self, index, item):
        if not isinstance(item, self.item_class):
            raise TypeError(f'Item must be type {self.item_class.__name__}')
        item = self.force_unique_name(item)
        super().__setitem__(index, item)
    
    def insert(self, index, item):
        if not isinstance(item, self.item_class):
            raise TypeError(f'Item must be type {self.item_class.__name__}')
        self.force_unique_name(item)
        super().insert(index, item)
        
    @property
    def names(self):
        # convenient for gui to get all names easily
        return [item.name for item in self]
    
    def emit_update(self, event_data):
        # If a model item changes it names. Catch the name change here
        # and rename to a new unique name. 
        
        model_item, label, old_value, value = event_data
        
        if label == labels.NAME:
            names = [item.name for item in self]
            if names.count(value) > 1: # model item was assigned duplicate name
                self.force_unique_name(model_item)
                return  # renaming will trigger new update
            
        super().emit_update(event_data)
                
    def get_item_by_name(self, name):
        # convenient for gui to get item easily
        if name not in self.names:
            msg = f'No ModelItem exists with name: {name}'
        if self.names.count(name) > 1:
            # should not be possible, debugging only
            msg = f'Multiple ModelItems exists with name: {name}'
            raise KeyError(msg)
        return self[self.names.index(name)]
        
    def get_new_name(self):
        # Just add a counter to the defualt name for the new name. If new name 
        # already in self.names then the counter is increased until the
        # new name is not already in self.names
        new_name =  self.item_class.default_name + ' 1'
        i = 1
        while new_name in [item.name for item in self]:
            i += 1
            new_name = self.item_class.default_name + ' ' + str(i)
        return new_name     
    
    def force_unique_name(self, model_item):
        # rename model_item if model_item.name already in model_item.names
        for item in self:
            # if item is model_item:
            #     continue
            if model_item.name == item.name:
                model_item.name = self.get_new_name()
    
        return model_item
    
class DefaultNamedModelItemSequence(NamedModelItemSequence):
    # shieldings and biological clearance must always have an 'empty' or 
    # default item. THis object takes care that the item at index 0 cannot
    # be deleted. Deletion should be prevented by gui.
    
    empty_item_label = 'DefaultEmptyItemLabel'
    
    def __init__(self, items=None, item_class=None):
        super().__init__(items=items, item_class=item_class)
        
        # Always set the empty item at index zero
        if self.empty_item_label not in self.names:
           self.insert(0, self.get_empty_item())
        elif self.names.index(self.empty_item_label) != 0:
            # probably wont happen
            
            msg = 'ModelItem {self.empty_item_label} should be at index 0'
            raise IndexError(msg)
        
    def get_empty_item(self):
        return self.item_class(name=self.empty_item_label)
        
    def __delitem__(self, index):
          if index == 0:
              # Should be prevented by gui, raise error for debugging
              raise IndexError()
          else:
              super().__delitem__(index)
    
class ShieldingItemSequence(DefaultNamedModelItemSequence):
    empty_item_label = labels.EMPTY_SHIELDING

    # get_shielding by name can be renamed to get_item_by_name in all code
    # keep for now
    def get_shielding_by_name(self, shielding_name):
        return super().get_item_by_name(shielding_name)

class BiologicalClearancetemSequence(DefaultNamedModelItemSequence):
    empty_item_label = labels.EMPTY_BIOLOGICAL_CLEARANCE
    
    # Legacy 
    @classmethod
    def from_dict(cls, project_dct):
        # Ugly code to be compatible with old psp files
        
        if labels.BIOLOGICAL_CLEARANCE_MODEL in project_dct.keys():
            # Read new biological clearance model
            lst = project_dct[labels.BIOLOGICAL_CLEARANCE_MODEL]
            items = [model_items.BiologicalClearance.from_dict(item)\
                     for item in lst]
            
        else:
            # Read old biological halflife and convert to 1 fraction 
            # clearance model
            items = []
            for source in project_dct[labels.SOURCES_NM]:
                apply = source.pop(labels.APPLY_BIOLOGICAL_DECAY, False)
                halflife = source.pop(labels.BIOLOGICAL_HALFLIFE, False)
                
                item = model_items.BiologicalClearance(apply_fraction1=apply,
                                                       halflife1=halflife,
                                                       fraction1=1)
                if item not in items: # only keep unique clearance models
                    items += [item]
                source[labels.BIOLOGICAL_CLEARANCE_MODEL] = item.name
            
     
        return cls(items=items, item_class=model_items.BiologicalClearance)



class Model(Observable):
    _floorplan = None
    _selected_item = None
    filename = None
    
    
    EVENT_UPDATE_FLOORPLAN = 'event_update_floorplan'    
    
    def __init__(self, floorplan=None, dosemap=None, dosemap_style=None, 
                 shieldings=None, walls=None, critical_points=None, 
                 sources_ct=None, sources_nm=None, sources_xray=None,
                 biological_clearance=None):  
        

        Observable.__init__(self, log_level=LOG_LEVEL)
        # create empty model possibility for gui
        if floorplan is None:
            floorplan = Floorplan()
        if dosemap is None:
            dosemap = Dosemap()
        if dosemap_style is None:
            dosemap_style = DosemapStyle()

        if shieldings is None:
            shieldings = ShieldingItemSequence(item_class=model_items.Shielding)
            
            s1 = model_items.Shielding(name='Lead 2mm', color='blue', linewidth=2, 
                                       materials=[['Lead', 0.2]])
            
            s2 = model_items.Shielding(name='Concrete 10cm', color='black', 
                                       linewidth=2, 
                                       materials=[['Concrete', 10]])
            shieldings += [s1, s2]
           
        if biological_clearance is None:
            biological_clearance = BiologicalClearancetemSequence(item_class=model_items.BiologicalClearance)
            
            b1 = model_items.BiologicalClearance(name='Thyroid I-131',
                                                 apply_fraction1=True,
                                                 fraction1=0.5,
                                                 halflife1=8)
            
            b2 = model_items.BiologicalClearance(name='Lu-177 DOTATATE',
                                                 apply_fraction1=True,
                                                 fraction1=0.5,
                                                 halflife1=24)
            
            biological_clearance += [b1, b2]
            
            
        if walls is None:
            walls = ModelItemSequence(item_class=model_items.Wall)
        if critical_points is None:
            critical_points = NamedModelItemSequence(item_class=model_items.CriticalPoint)
        if sources_ct is None:
            sources_ct = NamedModelItemSequence(item_class=model_items.SourceCT)
        if sources_nm is None:
            sources_nm = NamedModelItemSequence(item_class=model_items.SourceNM)
        if sources_xray is None:
            sources_xray = NamedModelItemSequence(item_class=model_items.SourceXray)

        self.constants = CONSTANTS
        self.dosemap = dosemap                
        self.floorplan = floorplan

        self.dosemap_style = dosemap_style
        
        self.shieldings = shieldings  
        self.biological_clearance = biological_clearance
        self.walls = walls        
        self.critical_points = critical_points        
        self.sources_nm = sources_nm
        self.sources_ct = sources_ct
        self.sources_xray = sources_xray        
        
        self.set_callbacks()
        
        self.item_selector = ModelItemSelector(self)
        #self.connect_to_containers()
        
    def __str__(self):
        return yaml.dump(self.to_dict())
        
        
    def set_callbacks(self):

        self.shieldings.connect(self, self.shieldings.EVENT_UPDATE_ITEM,
                                self.update_shielding)
        
        self.shieldings.connect(self, self.shieldings.EVENT_UPDATE_ITEM,
                                self.update_clearance)
        
    def remove_item(self, item):
        container = self.container_for_item(item)
        container.remove(item)
        
    def update_shielding(self, event_data):
        # called when a shielding is changed. Check for change in name
        # and update the references for all walls
        self.logger.debug(f'Update shielding with event_data {str(event_data)}')
        item, label, old_value, value = event_data

        
            
        if label == labels.NAME:
            # name of shielding changed!
            
            #update references in walls to ensure a consistent model
            for wall in self.walls:
                if wall.shielding == old_value:                    
                    wall.shielding = value
    
        # If shielding color or linewidth changed generate event for walls
        elif label == labels.COLOR:
            
            for wall in self.walls:
                if wall.shielding == item.name:

                    event_data = (labels.COLOR, item.color, item.color)
                    wall.emit(wall.EVENT_UPDATE, event_data)
                    
        elif label == labels.LINEWIDTH:
            for wall in self.walls:
                if wall.shielding == item.name:
                    event_data = (labels.LINEWIDTH, item.linewidth, item.linewidth)
                    wall.emit(wall.EVENT_UPDATE, event_data)
                    
    def update_clearance(self, event_data):
        self.logger.debug(f'Update shielding with event_data {str(event_data)}')
        item, label, old_value, value = event_data

        if label == labels.NAME:
            # name of shielding changed!
            
            #update references in walls to ensure a consistent model
            for item in self.biological_clearance:
                if item.biological_clearance == old_value:                    
                    item.biological_clearance = value
                    
    def add_item(self, item):
        # add a item of any type used by gui
        sequence = self.container_for_item(item)
        sequence.append(item)
            
    
    
        
    @property
    def floorplan(self):
        if self._floorplan is None:
            self._floorplan = model_items.Floorplan()
        return self._floorplan
    
    @floorplan.setter
    def floorplan(self, floorplan):
        self._floorplan = floorplan
        
        # new floorplan reset extent of dosemap
        self.match_extent_to_floorplan()
        self.emit(self.EVENT_UPDATE_FLOORPLAN, self.floorplan)
        
    def shift_cm(self, dx_cm, dy_cm):

         self._shift_walls_cm(dx_cm, dy_cm)
         self._shift_sources_cm(dx_cm, dy_cm)
         
    def _shift_walls_cm(self, shiftx, shifty):
         for wall in self.walls:
             vertices = copy.deepcopy(wall.vertices)
             vertices[0][0] += shiftx
             vertices[1][0] += shiftx
             vertices[0][1] += shifty
             vertices[1][1] += shifty
             
             self.logger.debug('Shift Wall form {wall.vertices}')
             wall.vertices = vertices
             
    def _shift_sources_cm(self, shiftx, shifty):
        
        
         containers = [self.critical_points, self.sources_nm,
                       self.sources_xray, self.sources_ct]
         
         for container in containers:
             for item in container:
                 position = item.position.copy()
                 position[0] += shiftx   
                 position[1] += shifty
                 item.position = position
                 
    def get_model_items_by_label(self, label):
        if label == labels.SOURCES_CT:
            return self.sources_ct
        elif label == labels.SOURCES_XRAY:
            return self.sources_xray
        elif label == labels.SOURCES_NM:
            return self.sources_nm
        elif label == labels.CRITICAL_POINTS:
            return self.critical_points
        elif label == labels.SHIELDINGS:
            return self.shieldings
        elif label == labels.WALLS:
            return self.walls
        elif label == labels.FLOORPLAN:
            return self.floorplan
        elif label == labels.DOSEMAP:
            return self.dosemap
        elif label == labels.BIOLOGICAL_CLEARANCE_MODEL:
            return self.biological_clearance
        else:
            raise KeyError(label)


        
    def container_for_item(self, item):
        if isinstance(item, model_items.SourceCT):
            container = self.sources_ct
        elif isinstance(item, model_items.SourceXray):
            container = self.sources_xray
        elif isinstance(item, model_items.SourceNM):
            container = self.sources_nm
        elif isinstance(item, model_items.Wall):
            container = self.walls
        elif isinstance(item, model_items.CriticalPoint):
            container = self.critical_points
        elif isinstance(item, model_items.Shielding):
            container = self.shieldings
        elif isinstance(item, model_items.BiologicalClearance):
            container = self.biological_clearance
        else:
            raise TypeError(type(item))
            
        if item not in container:
            raise IndexError()
            
        return container
        
            
    def match_extent_to_floorplan(self):
        self.dosemap.extent = self.floorplan.extent
        
   
    @property
    def shielding_dict(self):
        return {s.name: s for s in self.shieldings}
        
    def get_shielding_by_name(self, shielding_name):
        if len(self.shieldings) == 0: return None
        if shielding_name is None: return None
        
        shielding = [shielding for shielding in self.shieldings\
                         if shielding.name == shielding_name]
            
        if len(shielding) > 1:
            msg = f'Multiple shieldings exists with name: {shielding_name}'
            raise KeyError(msg)
        elif len(shielding) == 0:
            msg = f'No shieldings exists with name: {shielding_name}'
            raise KeyError(msg)
        return shielding[0]
    
    
    

    @classmethod
    def from_dict(cls, dct): 
        floorplan = Floorplan.from_dict(dct[labels.FLOORPLAN])

        
        
        # HACK for compatibility for now fix later
        dosemap_dct = dct.get(labels.DOSEMAP, None)
        if dosemap_dct is None:
            dosemap = Dosemap(grid_matrix_size=100, 
                                          engine=labels.RADTRACER)
        else:
            dosemap = Dosemap.from_dict(dosemap_dct)
            
        
        
        dosemap_style = DosemapStyle.from_dict(
                                        dct.get(labels.DOSEMAP_STYLE, {}))
        
        
        
        
        shieldings = [model_items.Shielding.from_dict(item)\
                      for item in dct[labels.SHIELDINGS]]
            
        shieldings = ShieldingItemSequence(items=shieldings, 
                                           item_class=model_items.Shielding)
            
        walls = [model_items.Wall.from_dict(item)\
                 for item in dct[labels.WALLS]]
            
        walls = ModelItemSequence(walls, item_class=model_items.Wall)
            
        critical_points = [model_items.CriticalPoint.from_dict(item)\
                           for item in dct[labels.CRITICAL_POINTS]]
            
        critical_points = ModelItemSequence(critical_points, 
                                     item_class=model_items.CriticalPoint)
            
        sources_ct = [model_items.SourceCT.from_dict(item)\
                      for item in dct[labels.SOURCES_CT]]
            
        sources_ct = ModelItemSequence(sources_ct, 
                                        item_class=model_items.SourceCT)
            
        
            
        if labels.BIOLOGICAL_CLEARANCE_MODEL in dct.keys():
            clearance = BiologicalClearancetemSequence.from_dict(dct[labels.BIOLOGICAL_CLEARANCE_MODEL])
        else:
            clearance = BiologicalClearancetemSequence.from_dict(dct)
            
        sources_nm = [model_items.SourceNM.from_dict(item)\
                      for item in dct[labels.SOURCES_NM]]

        sources_xray = [model_items.SourceXray.from_dict(item)\
                        for item in dct[labels.SOURCES_XRAY]]
            
        sources_xray = ModelItemSequence(sources_xray, 
                                          item_class=model_items.SourceXray)
        
     
        sources_nm = ModelItemSequence(sources_nm, 
                                        item_class=model_items.SourceNM)
            
        
        model = cls(floorplan, dosemap, dosemap_style, shieldings, walls, critical_points, 
                    sources_ct, sources_nm, sources_xray, clearance)

        return model
    
        
    def to_dict(self):
        floorplan = self.floorplan.to_dict()
        dosemap = self.dosemap.to_dict()
        dosemap_style = self.dosemap_style.to_dict()
        
    
        shieldings = [shielding.to_dict() for shielding in self.shieldings]
        walls = [wall.to_dict() for wall in self.walls]        
        critical_points = [critical_point.to_dict()\
                           for critical_point in self.critical_points]
                
        sources_ct      = [source.to_dict() for source in self.sources_ct]
        sources_nm      = [source.to_dict() for source in self.sources_nm]
        sources_xray    = [source.to_dict() for source in self.sources_xray]
            
        return {labels.FLOORPLAN:           floorplan,
                labels.DOSEMAP:             dosemap,
                labels.DOSEMAP_STYLE:       dosemap_style,
                labels.SHIELDINGS:          shieldings,
                labels.WALLS:               walls,
                labels.SOURCES_NM:          sources_nm,
                labels.SOURCES_XRAY:        sources_xray,
                labels.SOURCES_CT:          sources_ct,
                labels.CRITICAL_POINTS:     critical_points}


    def save_to_project_file(self, filename):    
        file, ext = os.path.splitext(filename)
        if ext.lower() == '.psp':
            filename = file + '.zip' # force saving old projects to ext zip
        
        self.filename = filename
                        
        project_dict = self.to_dict()
        image = project_dict[labels.FLOORPLAN].pop(labels.IMAGE)
        
        temp_yml = io.StringIO()
        yaml.dump(project_dict, temp_yml, default_flow_style=None)
        
        temp_img = io.BytesIO()
        imageio.imwrite(temp_img, image, format=".png")

        zf = zipfile.ZipFile(filename, "w")
        zf.writestr("project.yml", temp_yml.getvalue())
        zf.writestr("floorplan.png", temp_img.getvalue())
    
    
    @classmethod
    def load_from_project_file(cls, filename):
        print(f'Loading Project {filename}')
        try:
            print('Try Loading Zip')
            with zipfile.ZipFile(filename) as zf:
                with zf.open("floorplan.png", "r") as f:
                    image = imageio.imread(f)
                    
                    
                with zf.open("project.yml", "r") as f:
                    dct = yaml.safe_load(f)
                    dct[labels.FLOORPLAN][labels.IMAGE] = image
                    
                    model = cls.from_dict(dct)
                
                
                    # model.floorplan.load_image_from_file(f)
        
        except zipfile.BadZipFile:
            ### For backwards compatibility:
            print('Try Loading psp')
            if filename.endswith(".psp"):
                with open(filename, 'rb') as fp:
                    dct = pickle.load(fp)
                image = dct.pop("IMAGE_DATA")   
                dct[labels.FLOORPLAN][labels.IMAGE] = image
                dct[labels.FLOORPLAN].pop('Filename', None)
                model = cls.from_dict(dct)
                
            else:
                # IOError is picked up by GUI to show error dlg
                raise IOError(f'Could not read {filename}')
    
        model.filename = filename
        return model

class ModelItemSelector(Observable):
    model = None
    EVENT_SELECT_ITEM = 'event_select_item'
    _selected_item = None
    
    
    def __init__(self, model=None):
        Observable.__init__(self)
        self.connect_model(model)
        
    def disconnect_model(self):
        for container in (self.model.shieldings, 
                          self.model.walls, 
                          self.model.critical_points,
                          self.model.sources_nm, 
                          self.model.sources_ct, 
                          self.model.sources_xray,
                          self.model.biological_clearance):
            
            container.disconnect(self)
    
    def connect_model(self, model):
        if self.model is not None:
            self.disconnect_model()
        
        self.model = model
        

        for container in (self.model.shieldings, 
                          self.model.walls, 
                          self.model.critical_points,
                          self.model.sources_nm, 
                          self.model.sources_ct, 
                          self.model.sources_xray,
                          self.model.biological_clearance):
            
            container.connect(self, container.
                              EVENT_ADD_ITEM, self.item_added)
            
            container.connect(self, container.EVENT_WILL_REMOVE_ITEM, 
                              self.will_remove_item)
    
    def item_added(self, item):
        # make new item the selected item always
        self.select_item(item)
        
        
    def will_remove_item(self, item):
        # called just before removal of item
        if self.selected_item == item:
            # change selected item to something sensible
            container = self.model.container_for_item(item)
            index = container.index(item)
            if len(container) > 1:
                if index == 0:
                    new_selected_item = container[1]
                else:
                    new_selected_item = container[index-1]
            else:
                new_selected_item = None 
            
            self.select_item(new_selected_item)
            
    def select_item(self, item):
        # if item is self._selected_item:
        #     return
        self._selected_item = item
        self.emit(self.EVENT_SELECT_ITEM, self.selected_item)   
        
        
        
    @property
    def selected_item(self):
        return self._selected_item



if __name__ == "__main__":
    # import yaml
    # with open('test_model_in.yml') as file:
    #     dct = yaml.safe_load(file)
    # model = Model.from_dict(dct)
    file = '../example_projects/SmallProject/project.psp'
    model = Model.load_from_project_file(file)
    
