import os
import yaml
from copy import copy
from pyrateshield import models
from pyrateshield import labels
from collections.abc import Sequence


CONSTANTS_FILE = "constants.yml"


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


#TODO:
'''
Todo: nu worden alleen de isotopen uit de constants.yml (voorheen isotopes.yml) gelezen.
Hieruit moeten ook Materials, CT parameters en Xray parameters gelezen worden.

Bij de consistency_check() method moet gecontroleerd worden of de in de
shieldings gespecificeerde materials voorkomen in de constants. 

Wanneer Xray of CT bronnen aanwezig zijn moet gecontroleerd worden of de 
gekozen kVp in de Xray/CT parameters voorkomen.

Nu alleen Xray/CT Archer parameters aanwezig voor lood en beton.
'''


# CHANGELOG

"""
16/08 Marcel: line length 79 chars according to PEP8
"""
    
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
        return cls([models.Isotope.from_dict(item) for item in lst])
    
    @classmethod
    def from_yaml(cls):
        try:
            wdir = os.path.split(__file__)[0]
        except:
            wdir = os.getcwd()
            
        filename = os.path.join(wdir, CONSTANTS_FILE)        
        
        with open(filename) as f:
            constants = yaml.safe_load(f)
        
        return cls.from_list(constants[labels.ISOTOPES])
    
    def __str__(self):
        return "\n".join([str(item) for item in self])



class Model:
    #FIXME: 
    # @Marcel: Ik heb de getters en setters zonder functie even weg gehaald 
    # voor de overzichtelijkheid. Kunnen uiteraard zo weer terug.
    
    def __init__(self, floor_plan, dose_map, shieldings, walls, 
                 critical_points, sources_ct, sources_nm, sources_xray):        
        self.isotopes = Isotopes.from_yaml()
        
        self.floor_plan = floor_plan
        self.dose_map = dose_map
        
        self.shieldings = shieldings
        self.walls = walls
        self.critical_points = critical_points
        
        self.sources_nm = sources_nm
        self.sources_ct = sources_ct
        self.sources_xray = sources_xray
    
    
    def consistency_check(self):
        isotope_names = [x.name for x in self.isotopes]
        if len(isotope_names) != len(set(isotope_names)):
            raise ValueError("Isotope name not unique")
            
        shielding_names = [x.name for x in self.shieldings]
        if len(shielding_names) != len(set(shielding_names)):
            raise ValueError("Shielding name not unique")
        
        shielding_colors = [x.color for x in self.shieldings]
        if len(shielding_colors) != len(set(shielding_colors)):
            raise ValueError("Shielding color not unique")
        
        for wall in self.walls:
            if wall.shielding not in shielding_names:
                msg = f"Undefined shielding name in wall: {wall.shielding}"
                raise ValueError(msg)
        
        for src in self.sources_nm:
            if src.isotope not in isotope_names:
                msg = f"Undefined isotope name in NM source: {src.isotope}"
                raise ValueError(msg)
    
        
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


    @classmethod
    def from_dict(cls, dct):
        floor_plan = models.Floorplan.from_dict( dct[labels.FLOOR_PLAN] )
        dose_map = models.Dosemap.from_dict( dct[labels.DOSE_MAP] )
        
        shieldings = [models.Shielding.from_dict(item)\
                      for item in dct[labels.SHIELDINGS]]
            
        walls = [models.Wall.from_dict(item)\
                 for item in dct[labels.WALLS]]
            
        critical_points = [models.CriticalPoint.from_dict(item)\
                           for item in dct[labels.CRITICAL_POINTS]]
            
        sources_ct = [models.SourceCT.from_dict(item)\
                      for item in dct[labels.SOURCES_CT]]
        sources_nm = [models.SourceNM.from_dict(item)\
                      for item in dct[labels.SOURCES_NM]]
            
        sources_xray = [models.SourceXray.from_dict(item)\
                        for item in dct[labels.SOURCES_XRAY]]
                
        return cls(floor_plan, dose_map, shieldings, walls, critical_points, 
                   sources_ct, sources_nm, sources_xray)

    def to_dict(self):
        floor_plan = self.floor_plan.to_dict()
        dose_map = self.dose_map.to_dict()
        
        shieldings = [shielding.to_dict() for shielding in self.shieldings]
        walls = [wall.to_dict() for wall in self.walls]        
        critical_points = [critical_point.to_dict() \
                           for critical_point in self.critical_points]
                
        sources_ct      = [source.to_dict() for source in self.sources_ct]
        sources_nm      = [source.to_dict() for source in self.sources_nm]
        sources_xray    = [source.to_dict() for source in self.sources_xray]
            
        return {labels.FLOOR_PLAN:          floor_plan,
                labels.DOSE_MAP:            dose_map,
                labels.SHIELDINGS:          shieldings,
                labels.WALLS:               walls,
                labels.SOURCES_NM:          sources_nm,
                labels.SOURCES_XRAY:        sources_xray,
                labels.SOURCES_CT:          sources_ct,
                labels.CRITICAL_POINTS:     critical_points,                
                }
               
        
        
if __name__ == "__main__":
    with open('test_model_in.yml') as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    model.consistency_check()

    with open('test_model_out.yml', "w") as f:
        yaml.dump(model.to_dict(), f, default_flow_style=False)
    
    print("Nr of walls:", len(model.walls))
    print("Nr of walls with shielding:", len(model.walls_with_shielding))
        
    print("Nr of NM sources:", len(model.sources_nm))
    print("Nr of NM sources with isotope:", len(model.sources_nm_with_isotope))
