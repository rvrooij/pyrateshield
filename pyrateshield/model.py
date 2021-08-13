import os
import yaml
from copy import copy
from pyrateshield import models
import imageio

from pyrateshield import labels

from collections.abc import Sequence


class ToImplementForGUI:
    ColorBarTicks: float
    ColorMapAlpha: float
    ColorMapAlphaGradient: bool
    ColorMapAlphaLogScale: bool
    ColorMapMax: float
    ColorMapMin: float
    ColormapName: str
    ContourLines = []
    DisplayUnits: str

class Isotope:       
    def __init__(self, name=None, half_life=None, self_shielding_options=None):
        self.name = name
        self.half_life = half_life
        self.self_shielding_options = self_shielding_options

    @classmethod
    def from_dict(cls, dct):
        return cls(**dct)

    def to_dict(self):
        return {
            "name": self.name,
            "half-life": self.half_life,
            "self_shielding_options": self.self_shielding_options
        }
        
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])
    
    
class Isotopes(Sequence):
    def __init__(self, isotopes):
        self._isotopes = isotopes

    def __len__(self):
        return len(self._isotopes)
    
    
    def __getitem__(self, idx):
        if isinstance(idx, str):
            items = [item for item in self if item.name==idx]
            if len(items) > 1 or len(items) == 0:
                raise IndexError(idx)
            else:
                return self[self.index(items[0])]            
        return self._isotopes[idx]
       
    
    @classmethod
    def from_list(cls, lst):
        return cls([Isotope.from_dict(item) for item in lst])
    
    @classmethod
    def from_yaml(cls):
        try:
            wdir = os.path.split(__file__)[0]
        except:
            wdir = os.getcwd()
            
        filename = os.path.join(wdir, labels.ISOTOPE_FILE)
        
        
        with open(filename) as file:
            isotopes_lst = yaml.safe_load(file)
        
        return cls.from_list(isotopes_lst)
    
    def __str__(self):
        return "\n".join([f"{item}" for item in self])
        
        
    

class Model:
    _walls = None
    _sources = None
    _critical_points = None
    _shieldings = None   
    _floor_plan = None
    _pixel_size_cm = None
    _origin_cm = None
    _sources_ct = None
    _sources_nm = None
    _sources_xray = None
    _grid_matrix_size = None
    _isotopes = None
    

    def __init__(self, walls=None, sources_nm=None, sources_ct=None,
                 sources_xray=None, critical_points=None,
                 shieldings=None, floor_plan=None, pixel_size_cm=None,
                 origin_cm=None, grid_matrix_size=None):
        
        self.walls = walls
        self.sources_nm = sources_nm
        self.sources_ct = sources_ct
        self.sources_xray = sources_xray
        self.critical_points = critical_points
        self.shieldings = shieldings
        self.floorplan = floor_plan
        self.pixelsize_cm = pixel_size_cm
        self.origin_cm = origin_cm
        self.grid_matrix_size = grid_matrix_size
        
    @property
    def walls(self):
        return self._walls
    
    @walls.setter
    def walls(self, walls):
        self._walls = walls
        
    @property
    def sources_ct(self):
        return self._sources_ct
    
    @sources_ct.setter
    def sources_ct(self, sources_ct):
        self._sources_ct = sources_ct
        
    @property
    def sources_xray(self):
        return self._sources_xray
    
    @sources_xray.setter
    def sources_xray(self, sources_xray):
        self._sources_xray = sources_xray
        
    @property
    def sources_nm(self):
        return self._sources_nm
    
    @sources_nm.setter
    def sources_nm(self, sources_nm):
        self._sources_nm = sources_nm
    
    @property
    def critical_points(self):
        return self._critical_points
        
    @critical_points.setter
    def critical_points(self, critical_points):
        self._critical_points = critical_points
        
    @property
    def shieldings(self):
        return self._shieldings
    
    @shieldings.setter
    def shieldings(self, shieldings):
        self._shieldings = shieldings
    
    @property
    def floor_plan(self):
        if self._floor_plan is None:
            # allow empty floor plans
            raise NotImplementedError()
        return self._floor_plan
    
    @floor_plan.setter
    def floor_plan(self, floor_plan):
        if isinstance(floor_plan, str):
            # read file here 2Do
            raise NotImplementedError()
        self._floorplan_file = floor_plan
    
    @property
    def pixelsize_cm(self):
        return self._pixelsize_cm
    
    @pixelsize_cm.setter
    def pixelsize_cm(self, pixelsize_cm):
        self._pixelsize_cm = pixelsize_cm
    
    @property
    def origin_cm(self):
        return self._origin_cm
    
    @origin_cm.setter
    def origin_cm(self, origin_cm):
        self._origin_cm = origin_cm
        
    @property
    def dose_map_grid_size(self):
        return self._dose_map_grid_size
    
    @dose_map_grid_size.setter
    def dose_map_grid_size(self, dose_map_grid_size):
        self._dose_map_grid_size = dose_map_grid_size
        
    @property
    def grid_matrix_size(self):
        """
        Number of vertical grid samples
        """
        if self._grid_matrix_size is None:
            self._grid_matrix_size = 100
        return self._grid_matrix_size
    
    
    @property
    def isotopes(self):
        if self._isotopes is None:
            self._isotopes = Isotopes.from_yaml()
        return self._isotopes
    
    @grid_matrix_size.setter
    def grid_matrix_size(self, grid_matrix_size):
        
        self._grid_matrix_size = grid_matrix_size
    
    @property
    def walls_with_shielding(self):
        walls_with_shielding = []
        for wall in self.walls:
            
            wall_with_shielding = copy(wall)
            
            shielding = [shielding for shielding in self.shieldings\
                         if shielding.name == wall.shielding][0]
                
            wall_with_shielding.shielding = shielding
            
            walls_with_shielding += [wall_with_shielding]
        return walls_with_shielding
    
    @property
    def sources_nm_with_isotope(self):
        sources_with_isotope = []
        for source in self.sources_nm:
            source_with_isotope = copy(source)
            isotope = self.isotopes[source.isotope]
            source_with_isotope.isotope = isotope
            sources_with_isotope += [source_with_isotope]
        return sources_with_isotope
        
    def get_pyshield_dosemap(self):
        raise NotImplementedError
        
    def get_radtracer_dosemap(self):
        raise NotImplementedError

    @classmethod
    def from_dict(cls, dct, floor_plan_file=None):
        
        shieldings = []
        for shielding in dct[labels.SHIELDINGS]:
            shieldings += [models.Shielding.from_dict(shielding)]
            
        walls = []
        for wall in dct[labels.WALLS]:
            walls += [models.Wall.from_dict(wall)]
            
 
        nm_sources_lst = dct.get(labels.SOURCES_NM, [])
        xray_sources_lst = dct.get(labels.SOURCES_XRAY, [])
        ct_sources_lst = dct.get(labels.SOURCES_CT, [])

        
        sources_nm = []
        for source_dct in nm_sources_lst:
            sources_nm += [models.SourceNM.from_dict(source_dct)]
                 
        sources_xray = []
        for source_dct in xray_sources_lst:
            sources_xray += [models.SourceXray.from_dict(source_dct)]
                
        sources_ct = []
        for source_dct in ct_sources_lst:
            sources_ct += [models.SourceCT.from_dict(source_dct)]
            
        critical_points = []
        
        critical_points_lst = dct.get(labels.CRITICAL_POINTS, [])
        
        
        for critical_point_lst in critical_points_lst:
            point = models.CriticalPoint.from_dict(critical_point_lst)
            critical_points += [point]
            
            
        origin_cm = dct.get(labels.ORIGIN_CM, None)
        
        pixelsize_cm = dct.get(labels.PIXEL_SIZE_CM, None)
                
        
        if floor_plan_file:
            floor_plan = imageio.imread(floor_plan_file)
        else:
            # allow empty floorplans
            floor_plan = None
        

            
        grid_matrix_size = dct.get(labels.GRID_MATRIX_SIZE, None)
        
        return cls(walls=walls, 
                   sources_nm=sources_nm, 
                   sources_ct=sources_ct,
                   sources_xray=sources_xray,
                   critical_points=critical_points, 
                   shieldings=shieldings, 
                   floor_plan=floor_plan,
                   pixel_size_cm=pixelsize_cm,
                   origin_cm=origin_cm,
                   grid_matrix_size=grid_matrix_size)
          

    def to_dict(self):
        
        shieldings_lst = [shielding.to_dict() for shielding in self.shieldings]
        
       
            
        walls_lst = [wall.to_dict() for wall in self.walls]
            
        
        
        critical_points_lst = [critical_point.to_dict()\
                               for critical_point in self.critical_points]
            
        sources_nm      = [source.to_dict() for source in self.sources_nm]
        sources_xray    = [source.to_dict() for source in self.sources_xray]
        sources_ct      = [source.to_dict() for source in self.sources_ct]
        
            
        return {labels.SHIELDINGS:          shieldings_lst,
                labels.WALLS:               walls_lst,
                labels.SOURCES_NM:          sources_nm,
                labels.SOURCES_XRAY:        sources_xray,
                labels.SOURCES_CT:          sources_ct,
                labels.CRITICAL_POINTS:     critical_points_lst,
                labels.PIXEL_SIZE_CM:       self.pixelsize_cm,
                labels.ORIGIN_CM:           self.origin_cm,
                labels.GRID_MATRIX_SIZE:    self.grid_matrix_size}
                
    @classmethod
    def from_yaml(cls, yaml_file):
        with open(yaml_file) as file:
            document = yaml.safe_load(file)
        
        
        # force floor plan is always in same folder as yaml file
        floor_plan_file = document.get(labels.FLOOR_PLAN, None)   
        
        folder = os.path.split(yaml_file)[0]
        
        if floor_plan_file:
            floor_plan_file = os.path.join(folder, floor_plan_file)
            
        return cls.from_dict(document, floor_plan_file=floor_plan_file)
        
    
    def to_yaml(self, yaml_file):
        yaml.dump(self.to_dict(), open(yaml_file, 'w'))
        
        folder = os.path.split(yaml_file)[0]
        imageio.imwrite(os.path.join(folder, labels.FLOOR_PLAN_FILE),  self.floorplan)
        
        
if __name__ == "__main__":
    isotopes = Isotopes.from_yaml()
    
    model = Model.from_yaml('test_model_in.yml')
    
    
    
    # filename = "projects/Project/layout.yml"
    # constantfilename = "pyrateshield/constants.yml"
    # results = "projects/AZU - simplified/layout.yml"
    # layout = Layout(constantfilename)
    # layout.import_yaml(filename)
    # print(yaml.dump(layout))
    # layout.export_yaml(filename)

    # print(layout.get_isotope_names())
