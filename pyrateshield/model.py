import os
import zipfile
import io
import yaml
import pickle
import copy
import imageio
from PyQt5.QtCore import QObject, pyqtSignal

from pyrateshield.constants import CONSTANTS
from pyrateshield import model_items

from pyrateshield.model_sequences import (#ClearanceItemSequence, 
                                          Walls,
                                          SourcesNM,
                                          SourcesCT,
                                          SourcesXray,
                                          CriticalPoints,
                                          Shieldings,
                                          Materials,
                                          Clearances)
                                          #NamedModelItemSequence, 
                                          #ShieldingItemSequence,
                                          #MaterialItemSequence)

from pyrateshield.floorplan_and_dosemap import Dosemap, Floorplan, DosemapStyle, MeasuredGeometry
from pyrateshield import labels


class Defaults:
    def __init__(self):
        try:
            wdir = os.path.split(__file__)[0] 
        except:
            wdir = os.getcwd()
            
        self._defaults = yaml.safe_load(open(os.path.join(wdir, 'defaults.yml')))
        
        clearances = self._defaults[labels.CLEARANCE]
        clearances = [model_items.Clearance.from_dict(item) for item in clearances]
        self.clearances = clearances
        
        materials = self._defaults[labels.MATERIALS]
        materials = [model_items.Material.from_dict(item) for item in materials]
        self.materials = materials
        
        shieldings = self._defaults[labels.SHIELDINGS]
        shieldings = [model_items.Shielding.from_dict(item) for item in shieldings]
        self.shieldings = shieldings
        

DEFAULTS = Defaults()


class Model(QObject):
    itemSelected = pyqtSignal(object)
    
    filename            = None

    
    EVENT_UPDATE_FLOORPLAN = 'event_update_floorplan'    
    
    def __init__(self, 
                 floorplan          =None, 
                 dosemap            =None, 
                 dosemap_style      =None, 
                 shieldings         =None, 
                 walls              =None, 
                 critical_points    =None, 
                 sources_ct         =None, 
                 sources_nm         =None, 
                 sources_xray       =None,
                 clearances         =None, 
                 materials          =None,
                 legacy_y           =True):  
        
        QObject.__init__(self)
     
        # create empty model possibility for gui
        
        
        self.constants = CONSTANTS
        if floorplan is None:
            floorplan = Floorplan()
            
        if dosemap is None:
            dosemap = Dosemap()
            
        if dosemap_style is None:
            dosemap_style = DosemapStyle()
            
            
        self.floorplan      = floorplan
        self.dosemap        = dosemap
        self.dosemap_style  = dosemap_style
        
        self.floorplan.setParent(self)
        self.dosemap.setParent(self)
        self.dosemap_style.setParent(self)

        self.shieldings         = Shieldings(items=shieldings, parent=self)
        self.walls              = Walls(items=walls, parent=self)
        self.critical_points    = CriticalPoints(items=critical_points, parent=self)
        self.sources_ct         = SourcesCT(items=sources_ct, parent=self)
        self.sources_nm         = SourcesNM(items=sources_nm , parent=self)
        self.sources_xray       = SourcesXray(items=sources_xray, parent=self)
        self.clearances         = Clearances(items=clearances, parent=self)
        self.materials          = Materials(items=materials, parent=self)
        
        if legacy_y:
            self.set_legacy_y()

        # force origin at (0, 0), shift older pyrateshield models
        self.zero_origin()
        #self.match_extent_to_floorplan()
        self.fix_none_entries()
        
        #self.item_selector = ModelItemSelector(self)
    
    def fix_none_entries(self):
        for shielding in self.shieldings:
            materials = shielding.materials
            if materials[0][0] is None:
                materials[0][0] = Materials.empty_item_name
            if len(materials) > 1:
                if materials[1][0] is None:
                    materials[1][0] = Materials.empty_item_name
        
        
     
             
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
            
    
    def select_item(self, item):
        self.itemSelected.emit(item)
        
    def zero_origin(self):
        # old psp files had an origin option, origin is now always at (0, 0)
        
        origin = self.floorplan.geometry.origin_cm
        
        if origin[0] != 0 or origin[1] != 0:
            self.shift_cm(origin[0], origin[1])
            self.floorplan.geometry.origin_cm = [0, 0]
            
        
    def __str__(self):
        return yaml.dump(self.to_dict())

    def delete_item(self, item):
        sequence = self.sequence_for_item(item)
        sequence.deleteItem(item)

    def add_item(self, item):
        # add a item of any type used by gui
        sequence = self.sequence_for_item(item)
        sequence.addItem(item)
 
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
                 
    def get_sequence_by_label(self, label):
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
        elif label == labels.CLEARANCE:
            return self.clearances
        elif label == labels.MATERIALS:
            return self.materials
        elif label == labels.PIXEL_SIZE_CM:
            return self.floorplan
        else:
            raise KeyError(label)

    def sequence_for_item(self, item):
        return self.get_sequence_by_label(item.label)
    
    # def match_extent_to_floorplan(self):
    #     self.dosemap.extent = self.floorplan.extent
        
    @classmethod
    def from_dict(cls, dct): 
        floorplan = Floorplan.from_dict(dct[labels.FLOORPLAN])
        

        dosemap_dct = dct.get(labels.DOSEMAP, None)
        
        if dosemap_dct is not None:
            dosemap = Dosemap.from_dict(dosemap_dct)
        else:
            dosemap = None
            
        material_lst = dct.get(labels.MATERIALS, None)
        if material_lst is not None:
            materials = [model_items.Material.from_dict(item) for item in material_lst]
        else:
            materials = []
        if labels.EMPTY_MATERIAL not in [item.name for item in materials]:
            materials = [model_items.Material(name=labels.EMPTY_MATERIAL), *materials]
        
                
        dosemap_style = DosemapStyle.from_dict(
                                        dct.get(labels.DOSEMAP_STYLE, None))
        
                
        shieldings = [model_items.Shielding.from_dict(item)\
                      for item in dct[labels.SHIELDINGS]]
            
            
        walls = [model_items.Wall.from_dict(item)\
                 for item in dct[labels.WALLS]]
            
            
        critical_points = [model_items.CriticalPoint.from_dict(item)\
                           for item in dct[labels.CRITICAL_POINTS]]
    
        clearances = [model_items.Clearance.from_dict(item)\
                      for item in dct[labels.CLEARANCE]]
            
        if labels.EMPTY_CLEARANCE not in [item.name for item in clearances]:
            clearance = model_items.Clearance(name=Clearances.empty_item_name)
            clearances = [clearance, *clearances]
        
        
            
        sources_ct = [model_items.SourceCT.from_dict(item)\
                      for item in dct[labels.SOURCES_CT]]
            
        sources_nm = [model_items.SourceNM.from_dict(item)\
                      for item in dct[labels.SOURCES_NM]]

        sources_xray = [model_items.SourceXray.from_dict(item)\
                        for item in dct[labels.SOURCES_XRAY]]

        
        model = cls(floorplan=floorplan, 
                    dosemap=dosemap, 
                    dosemap_style=dosemap_style, 
                    shieldings=shieldings, 
                    walls=walls, 
                    critical_points=critical_points, 
                    sources_ct=sources_ct, 
                    sources_nm=sources_nm, 
                    sources_xray=sources_xray, 
                    clearances=clearances,
                    materials=materials)

        return model
    
        
    def to_dict(self):
        
        return {labels.FLOORPLAN:           self.floorplan.to_dict(),
                labels.DOSEMAP:             self.dosemap.to_dict(),
                labels.DOSEMAP_STYLE:       self.dosemap_style.to_dict(),
                labels.SHIELDINGS:          self.shieldings.to_dict(),
                labels.WALLS:               self.walls.to_dict(),
                labels.SOURCES_NM:          self.sources_nm.to_dict(),
                labels.SOURCES_XRAY:        self.sources_xray.to_dict(),
                labels.SOURCES_CT:          self.sources_ct.to_dict(),
                labels.CRITICAL_POINTS:     self.critical_points.to_dict(),
                labels.CLEARANCE:           self.clearances.to_dict(),
                labels.MATERIALS:           self.materials.to_dict()}
    
    


    def save_to_project_file(self, filename):    
        file, ext = os.path.splitext(filename)
        if ext.lower() != '.zip':
            filename = file + '.zip' # force saving old projects to ext zip
        
        self.filename = filename
                        
        project_dict = self.to_dict()
        image = project_dict[labels.FLOORPLAN].pop(labels.IMAGE)
        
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
        

if __name__ == "__main__":
    # import yaml
    # with open('test_model_in.yml') as file:
    #     dct = yaml.safe_load(file)
    # model = Model.from_dict(dct)
    file = '../example_projects/SmallProject/project.zip'
    # file = 'C:/Users/757021/git/pyrateshield/example_projects/Nucleaire Geneeskunde.psp'
    model = Model.load_from_project_file(file)
    
