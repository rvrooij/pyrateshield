import os
import yaml
from copy import copy
from pyrateshield import model_items
from pyrateshield import labels
from collections.abc import Sequence
from pyrateshield.model_items import Constants # @Rob is een instance van jouw Constance class





# CHANGELOG

"""
16/08 Marcel: line length 79 chars according to PEP8
"""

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





    


class Model:
    #FIXME: 
    # @Marcel: Ik heb de getters en setters zonder functie even weg gehaald voor de overzichtelijkheid. Kunnen uiteraard zo weer terug.
    #
    

    def __init__(self, floor_plan, dose_map, shieldings, walls, 
                 critical_points, sources_ct, sources_nm, 
                 sources_xray):        
        
        self.constants = Constants()
        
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
    
    def match_extent_to_floor_plan(self):
        origin = self.floor_plan.origin_cm
        imshape = self.floor_plan.image.shape
        pixel_size = self.floor_plan.pixel_size_cm
        
        
        extent = (-origin[0],
                  imshape[1] * pixel_size - origin[0],
                  -origin[1],
                  imshape[0] * pixel_size - origin[1])

        self.dose_map.extent = extent
        
    
    
    def consistency_check(self):
        """Checks if relations between model items are consistent."""
        
        shielding_names = [x.name for x in self.shieldings]
        if len(shielding_names) != len(set(shielding_names)):
            raise ValueError("Shielding name not unique")
        
        for shielding in self.shieldings:
            for material, thickness in shielding.materials:
                try:
                    self.constants.get_material_by_name(material)
                except IndexError:
                    raise ValueError("Undefined material in shielding: "
                                     f"{shielding.name}: {material}")
                try:
                    float(thickness)
                except ValueError:
                    raise ValueError(f"Illegal value for material thickness "
                                     "in shielding: "
                                     f"{shielding.name}: {thickness}")
        
        
        # Marcel: Wat mij betreft is het aan de gebruiker om kleuren te kiezen
        # unique of niet. Als we hier een erorr raisen dan moet dit in de 
        # interface onmogelijk gemaakt worden om te kiezen. 2DO
        shielding_colors = [x.color for x in self.shieldings]
        if len(shielding_colors) != len(set(shielding_colors)):
            raise ValueError("Shielding color not unique") 
        
        for wall in self.walls:
            if wall.shielding not in shielding_names:
                raise ValueError("Undefined shielding name in wall: "
                                 f"{wall.shielding}")
        
       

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
        floor_plan = model_items.Floorplan.from_dict( dct[labels.FLOOR_PLAN] )
        dose_map = model_items.Dosemap.from_dict( dct[labels.DOSE_MAP] )
        
        shieldings = [model_items.Shielding.from_dict(item)\
                      for item in dct[labels.SHIELDINGS]]
            
        walls = [model_items.Wall.from_dict(item)\
                 for item in dct[labels.WALLS]]
            
        critical_points = [model_items.CriticalPoint.from_dict(item)\
                           for item in dct[labels.CRITICAL_POINTS]]
            
        sources_ct = [model_items.SourceCT.from_dict(item)\
                      for item in dct[labels.SOURCES_CT]]
            
        sources_nm = [model_items.SourceNM.from_dict(item)\
                      for item in dct[labels.SOURCES_NM]]
            
        sources_xray = [model_items.SourceXray.from_dict(item)\
                        for item in dct[labels.SOURCES_XRAY]]
                
        return cls(floor_plan, dose_map, shieldings, walls, critical_points, 
                   sources_ct, sources_nm, sources_xray)

    def to_dict(self):
        floor_plan = self.floor_plan.to_dict()
        dose_map = self.dose_map.to_dict()
        
        shieldings = [shielding.to_dict() for shielding in self.shieldings]
        walls = [wall.to_dict() for wall in self.walls]        
        critical_points = [critical_point.to_dict()\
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
