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
    




class Model:
    #FIXME: 
    # @Marcel: Ik heb de getters en setters zonder functie even weg gehaald 
    # voor de overzichtelijkheid. Kunnen uiteraard zo weer terug.
    
    def __init__(self, floor_plan, dose_map, shieldings, walls, 
                 critical_points, sources_ct, sources_nm, sources_xray):        
        self.isotopes = models.Isotopes.from_yaml()
        
        self.floor_plan = floor_plan
        self.dose_map = dose_map
        
        self.shieldings = shieldings
        self.walls = walls
        self.critical_points = critical_points
        
        self.sources_nm = sources_nm
        self.sources_ct = sources_ct
        self.sources_xray = sources_xray
    
    
    @property
    def grid(self):
        return self.floor_plan.get_grid(self.dose_map.grid_matrix_size)
    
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
                
    def get_shielding_by_name(self, shielding_name):
        shielding = [shielding for shielding in self.shieldings\
                         if shielding.name == shielding_name]
            
        if len(shielding) == 0:
            raise KeyError(f'No shielding exists with name: {shielding.name}')
            
        if len(shielding) > 1:
            msg = f'Multiple shieldings exists with name: {shielding.name}'
            raise KeyError(msg)
            
        return shielding[0]
    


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
                labels.CRITICAL_POINTS:     critical_points}               
                
               
        
        
if __name__ == "__main__":
    with open('test_model_in.yml') as f:
        project_dict = yaml.safe_load(f)
        
    model = Model.from_dict(project_dict)
    model.consistency_check()

    with open('test_model_out.yml', "w") as f:
        yaml.dump(model.to_dict(), f, default_flow_style=False)
    
    print("Nr of walls:", len(model.walls))
    print("Nr of walls with shielding:", len(model.walls))
        
    print("Nr of NM sources:", len(model.sources_nm))
    print("Nr of NM sources with isotope:", len(model.sources_nm))
