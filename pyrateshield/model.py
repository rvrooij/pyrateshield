import os
import zipfile
import io
import yaml
import pickle
import imageio

from copy import deepcopy
from pyrateshield.constants import CONSTANTS
from pyrateshield.modelitem import ModelItem

from pyrateshield.model_sequences import (ModelItemSequence, 
                                          Walls,
                                          SourcesNM,
                                          SourcesCT,
                                          SourcesXray,
                                          CriticalPoints,
                                          Shieldings,
                                          Materials,
                                          Clearances)
                                        

from pyrateshield.floorplan_and_dosemap import Dosemap, Floorplan, DosemapStyle, MeasuredGeometry
from pyrateshield import labels

try:
    wdir = os.path.split(__file__)[0] 
except:
    wdir = os.getcwd()
    
filename = os.path.join(wdir, 'defaults.yml')
    
DEFAULTS = yaml.safe_load(open(filename))


class Model(ModelItem):
    
    filename            = None

    _attr_defaults = {labels.SOURCES_NM:        SourcesNM,
                      labels.SOURCES_CT:        SourcesCT,
                      labels.SOURCES_XRAY:      SourcesXray,
                      labels.CRITICAL_POINTS:   CriticalPoints,
                      labels.WALLS:             Walls,
                      labels.CLEARANCE:         Clearances,
                      labels.MATERIALS:         Materials,
                      labels.SHIELDINGS:        Shieldings,
                      labels.FLOORPLAN:         Floorplan,
                      labels.DOSEMAP:           Dosemap,
                      labels.DOSEMAP_STYLE:     DosemapStyle}
    
    _attr_dct = {
        "sources_nm":       labels.SOURCES_NM,
        "sources_ct":       labels.SOURCES_CT,
        "sources_xray":     labels.SOURCES_XRAY,
        "critical_points":  labels.CRITICAL_POINTS,
        "clearances":       labels.CLEARANCE,
        "materials":        labels.MATERIALS,
        "shieldings":       labels.SHIELDINGS,
        "floorplan":        labels.FLOORPLAN,
        "dosemap":          labels.DOSEMAP,
        "dosemap_style":    labels.DOSEMAP_STYLE,
        "walls":            labels.WALLS
        }
    
    
   
    
    def __init__(self, legacy_y=False, **kwargs):
        self.constants = CONSTANTS
        
        kwargs = self.prepare_init(**kwargs)
        
  
        ModelItem.__init__(self, **kwargs)
        
        self.set_defaults()
        
        for attr in self._attr_dct.keys():
            # print(attr)
            getattr(self, attr).setParent(self)
        
        

        if self.floorplan.geometry.origin == labels.BOTTOM_LEFT:
            # PyQt5 has top left as (0, 0), matplotlib bottom left
            # Flip all items in y if model is saved with matplotlib
            self.set_legacy_y()

        self.fix_none_entries()
    
    def set_defaults(self):
        if len(self.clearances) == 1:
            self.clearances = Clearances.from_list(DEFAULTS[labels.CLEARANCE])
        if len(self.materials) == 1:           
            self.materials = Materials.from_list(DEFAULTS[labels.MATERIALS])
        if len(self.shieldings) == 1:
            self.shieldings = Shieldings.from_list(DEFAULTS[labels.SHIELDINGS])
    
    def get_attr_from_label(self, label):
        if label in (labels.PIXEL_SIZE_CM, labels.GEOMETRY):
            return self.floorplan.geometry
        else:
            return super().get_attr_from_label(label)
        
        
    def prepare_init(self, **kwargs):

        for key, value in kwargs.items():
            if key in self._attr_dct.keys():
                label = self._attr_dct[key]
            else:
                label = key
            if isinstance(value, list):
                kwargs[key] = self._attr_defaults[label].from_list(value)
            elif isinstance(value, dict):
                
                kwargs[key] = self._attr_defaults[label].from_dict(value)
        return kwargs
        
    def to_dict(self):
        dct = {}
        for attr in self._attr_dct.keys():
            value  = getattr(self, attr)
            if hasattr(value, 'to_dict'):
                value = value.to_dict()
            elif hasattr(value, 'to_list'):
                value = value.to_list()
            else:
                raise AttributeError('Cannot serialize {attr}')
            dct[self._attr_dct[attr]] = value
        return dct
    
    def __str__(self):
        return yaml.dump(self.to_dict())

    def delete_item(self, item):
        sequence = self.sequence_for_item(item)
        if item in sequence:
            sequence.deleteItem(item)

    def add_item(self, item):
        # add a item of any type used by gui
        sequence = self.sequence_for_item(item)
        sequence.addItem(item)
 
    def sequence_for_item(self, item):
        return self.get_attr_from_label(item.label)
    
    def sort_model_items(self, items):
        # Used by UI to sort a bunch of selected items
        sorted_items = {}
        
        for item in items:
            if item.label not in sorted_items.keys():
                sorted_items[item.label] = []
            sorted_items[item.label] += [item]        
        return sorted_items
    
    def item_class_for_label(self, label):
        sequences = {label: item for label, item in self._attr_defaults\
                     if isinstance(item, ModelItemSequence)}
            
        if label in sequences.keys():
            return sequences[label].item_class
        
        else:
            raise KeyError(f'No sequence defined for label {label}')

    def save_to_project_file(self, filename):    
        file, ext = os.path.splitext(filename)
        if ext.lower() != '.zip':
            filename = file + '.zip' # force saving old projects to ext zip
        
        self.filename = filename
                        
        project_dict = self.to_dict()
        image = self.floorplan.image
        
        temp_yml = io.StringIO()
        yaml.dump(project_dict, temp_yml, default_flow_style=None)
        
        temp_img = io.BytesIO()
        imageio.imwrite(temp_img, image, format=".png")

        with zipfile.ZipFile(filename, "w") as zf:
            zf.writestr("project.yml", temp_yml.getvalue())
            zf.writestr("floorplan.png", temp_img.getvalue())
    
    
    @classmethod
    def load_from_project_file(cls, filename):
        try:
            with zipfile.ZipFile(filename) as zf:
                with zf.open("floorplan.png", "r") as f:
                    image = imageio.imread(f)
                with zf.open("project.yml", "r") as f:
                    dct = yaml.safe_load(f)
                 
                
                dct[labels.FLOORPLAN][labels.IMAGE] = image
                model = cls.from_dict(dct)
                
        
        except zipfile.BadZipFile:
            ### For backwards compatibility:
            success = False
            if filename.endswith(".psp"):
                try:
                    model = cls.load_old_psp_file(filename)
                    success = True
                except:
                    pass
                
            if not success:
                # IOError is picked up by GUI to show error dlg
                raise IOError(f'Could not read {filename}')
    
        model.filename = filename
        return model
    
    
# =============================================================================
#     LEGACY STUFF
# =============================================================================
    
    @classmethod
    def load_old_psp_file(cls, filename):
        ### For backwards compatibility:
        with open(filename, 'rb') as fp:
            dct = pickle.load(fp)
        
        image = dct.pop("IMAGE_DATA")   
        dct[labels.FLOORPLAN][labels.IMAGE] = image
        dct[labels.FLOORPLAN].pop('Filename', None)
        
        # ugly code to remove invalid key from older versions
        dct[labels.FLOORPLAN][labels.GEOMETRY].pop(False, False)
        
        return cls.from_dict(dct)

    def zero_origin(self):
         # old psp files had an origin option, origin is now always at (0, 0)
         
         origin = self.floorplan.geometry.origin_cm
         
         if origin[0] != 0 or origin[1] != 0:
             self.shift_cm(origin[0], origin[1])
             self.floorplan.geometry.origin_cm = [0, 0]  
    
    
    def fix_none_entries(self):
        for shielding in self.shieldings:
            materials = shielding.materials
            if materials[0][0] in (None, ''):
                materials[0][0] = Materials.empty_item_name
            if len(materials) > 1:
                if materials[1][0] in (None, ''):
                    materials[1][0] = Materials.empty_item_name
        
        for wall in self.walls:
            if wall.shielding in (None, ''):
                wall.shielding = Shieldings.empty_item_name
                
        # for sources in self.sources_nm:
        #     if source.
        
    
    def set_legacy_y(self):
        print('SET LEGACY Y COORDS')
        psize = self.floorplan.geometry.pixel_size_cm
        height = self.floorplan.image.shape[0]  
        for wall in self.walls:
            
            wall.vertices[0][1] = height* psize - wall.vertices[0][1]
            wall.vertices[1][1] = height* psize - wall.vertices[1][1]
        
        
        for point in [*self.sources_ct,
                      *self.sources_xray,
                      *self.sources_nm,
                      *self.critical_points]:
           
            point.position[1] = height* psize - point.position[1]
        
        
        
        if isinstance(self.floorplan.geometry, MeasuredGeometry):
            vvp = self.floorplan.geometry.vertices_pixels
            vvp[0][1] = height - vvp[0][1]
            vvp[1][1] = height - vvp[1][1]
        
        self.floorplan.geometry.origin = labels.TOP_LEFT

if __name__ == "__main__":
    # import yaml
    # with open('test_model_in.yml') as file:
    #     dct = yaml.safe_load(file)
    # model = Model.from_dict(dct)
    # file = '../example_projects/SmallProject/project.zip'
    # file = 'C:/Users/757021/git/pyrateshield/example_projects/Nucleaire Geneeskunde.psp'
    # model = Model.load_from_project_file(file)
    model = Model()
    
