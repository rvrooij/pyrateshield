import os
import yaml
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
            labels.NAME: self.name,
            labels.HALF_LIFE: self.half_life,
            labels.SELF_SHIELDING_OPTIONS: self.self_shielding_options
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
            if len(items) > 0 or len(items) == 0:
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
            isotopes_lst = yaml.load(file)
        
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
    

    def __init__(self, walls=None, sources=None, critical_points=None,
                 shieldings=None, floor_plan=None, pixel_size_cm=None,
                 origin_cm=None, grid_matrix_size=None):
        
        self.walls = walls
        self.sources = sources
        self.critical_points = critical_points
        self.shieldings = shieldings
        self.floorplan = floor_plan
        
        self.pixelsize_cm = pixel_size_cm
        self.origin_cm = origin_cm
        self.grid_matrix_size = grid_matrix_size
        
        
        # file = os.path.join(get_cwd(), self._constant_filename)
        # base_materials, isotopes = self.import_constants(file)
                                  
        # self.base_materials = base_materials
        # self.isotopes = isotopes
        
    
    # def import_constants(self, filename):
    #     with open(filename) as file:
    #         document = yaml.safe_load(file)

    #     for isotope in document[ISOTOPES]:
    #         new = models.Isotope(isotope)
    #         isotopes[new.Name] = new
            
    #     return isotopes
    

    
    @property
    def walls(self):
        return self._walls
    
    @walls.setter
    def walls(self, walls):
        self._walls = walls
        
        
    @property
    def sources(self):
        return self._sources
    
    @sources.setter
    def sources(self, sources):
        self._sources = sources
    
    
    @property
    def critical_points(self):
        return self._critical_points
    
    @critical_points.setter
    def walls(self, critical_points):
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
        self.pixelsize_cm = pixelsize_cm
    
    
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
    
    @grid_matrix_size.setter
    def grid_matrix_size(self, grid_matrix_size):
        
        self._grid_matrix_size = grid_matrix_size
    
        
    def get_pyshield_dosemap(self):
        raise NotImplementedError
        
    def get_radtracer_dosemap(self):
        raise NotImplementedError
        
    
    
    
    @classmethod
    def from_dict(cls, dct, floor_plan_file=None):
        
        shieldings = []
        for shielding in dct[labels.SHIELDINGS]:
            shieldings += models.Shielding.from_dict(shielding)
            
        walls = []
        for wall in dct[labels.WALLS]:
            walls += [models.Wall.from_dict(wall)]
            
        sources_dct = dct.get(labels.SOURCES, {})  
        nm_sources_lst = sources_dct.get(labels.NUCLEAR, [])
        xray_sources_lst = sources_dct.get(labels.XRAY, [])
        ct_sources_lst = sources_dct.get(labels.CT, [])
        
        sources = []
        for source_dct in nm_sources_lst:
            sources += [models.Nuclear.from_dict(source_dct)]
                           
        for source_dct in xray_sources_lst:
            sources += [models.Xray.from_dict(source_dct)]
                        
        for source_dct in ct_sources_lst:
            sources += [models.CT.from_dict(source_dct)]
            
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
        

            
        grid_matrix_size = dct.get([labels.GRID_MATRIX_SIZE], None)
        
        return cls(walls=walls, 
                   sources=sources, 
                   critical_points=critical_points, 
                   shieldings=shieldings, 
                   floor_plan=floor_plan,
                   pixel_size_cm=pixelsize_cm,
                   origin_cm=origin_cm,
                   grid_matrix_size=grid_matrix_size)
          

    def to_dict(self):
        shieldings_dict = {k: v.to_dict() for k, v in self.shieldings.items()}
        
        nm_sources_lst = [source.to_dict() for source in self.sources\
                          if isinstance(source, models.NUCLEAR)]
            
        ct_sources_lst = [source.to_dict() for source in self.sources\
                          if isinstance(source, models.CT)]
            
        xray_sources_lst = [source.to_dict() for source in self.sources\
                          if isinstance(source, models.Xray)]
            
            
        walls_lst = [wall.to_dict() for wall in self.walls]
            
        sources_dct = {labels.NUCLEAR: nm_sources_lst, 
                       labels.CT: ct_sources_lst,
                       labels.XRAY: xray_sources_lst}
        
        critical_points_lst = [critical_point.to_dict()\
                               for critical_point in self.critical_points]
            
        return {labels.SHIELDINGS: shieldings_dict,
                labels.WALLS: walls_lst,
                labels.SOURCES: sources_dct,
                labels.CRITICAL_POINTS: critical_points_lst,
                labels.PIXEL_SIZE_CM: self.pixelsize_cm,
                labels.ORIGIN_CM: self.origin_cm,
                labels.GRID_MATRIX_SIZE: self.grid_matrix_size}
                
                
                
        
    @classmethod
    def from_yaml(cls, yaml_file):
        with open(yaml_file) as file:
            document = yaml.safe_load(file)
        
        
        # force floor plan is always in same folder as yaml file
        floor_plan_file = document[labels.FLOOR_PLAN]    
        
        folder = os.path.split(yaml_file)[0]
        
        floor_plan_file = os.path.join(folder, floor_plan_file)
            
        return cls.from_dict(document, floor_plan_file=floor_plan_file)
        
    
    def to_yaml(self, yaml_file):
        yaml.dump(self.to_dict(), open(yaml_file, 'w'))
        
        folder = os.path.splot(yaml_file)[0]
        imageio.imwrite(os.path.join(folder, labels.FLOOR_PLAN_FILE),  self.floorplan)
        
        
if __name__ == "__main__":
    isotopes = Isotopes.from_yaml()
    
    
    
    # filename = "projects/Project/layout.yml"
    # constantfilename = "pyrateshield/constants.yml"
    # results = "projects/AZU - simplified/layout.yml"
    # layout = Layout(constantfilename)
    # layout.import_yaml(filename)
    # print(yaml.dump(layout))
    # layout.export_yaml(filename)

    # print(layout.get_isotope_names())
