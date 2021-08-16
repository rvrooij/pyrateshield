import os
import yaml
from copy import copy
from pyrateshield import model_items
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



class Constants:
    def __init__(self):
        try:
            wdir = os.path.split(__file__)[0] #os.path.dirname(os.path.abspath(__file__))
        except:
            wdir = os.getcwd()
            
        with open(os.path.join(wdir, CONSTANTS_FILE)) as f:
            constants = yaml.safe_load(f)

        self.materials = [model_items.Material.from_dict(item) for item in constants[labels.MATERIALS]]
        self.isotopes = [model_items.Isotope.from_dict(item) for item in constants[labels.ISOTOPES]]
        self.ct = [model_items.ArcherParams.from_dict(item) for item in constants[labels.CT_PARAMETERS]]
        self.xray = [model_items.ArcherParams.from_dict(item) for item in constants[labels.XRAY_PARAMETERS]]
    
    def get_isotope_by_name(self, name):
        return [x for x in self.isotopes if x.name == name][0]
    
    def get_material_by_name(self, name):
        return [x for x in self.materials if x.name == name][0]
    


class Model:
    #FIXME: 
    # @Marcel: Ik heb de getters en setters zonder functie even weg gehaald voor de overzichtelijkheid. Kunnen uiteraard zo weer terug.
    #
    
    def __init__(self, floor_plan, dose_map, shieldings, walls, critical_points, sources_ct, sources_nm, sources_xray):        
        self.constants = Constants()
        
        self.floor_plan = floor_plan
        self.dose_map = dose_map
        
        self.shieldings = shieldings
        self.walls = walls
        self.critical_points = critical_points
        
        self.sources_nm = sources_nm
        self.sources_ct = sources_ct
        self.sources_xray = sources_xray
    
    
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
                    raise ValueError(f"Undefined material in shielding: {shielding.name}: {material}")
                try:
                    float(thickness)
                except ValueError:
                    raise ValueError(f"Illegal value for material thickness in shielding: {shielding.name}: {thickness}")
        
        shielding_colors = [x.color for x in self.shieldings]
        if len(shielding_colors) != len(set(shielding_colors)):
            raise ValueError("Shielding color not unique")
        
        for wall in self.walls:
            if wall.shielding not in shielding_names:
                raise ValueError(f"Undefined shielding name in wall: {wall.shielding}")
        
        for src in self.sources_nm:
            try:
                self.constants.get_isotope_by_name(src.isotope)
            except IndexError:
                raise ValueError(f"Undefined isotope name in NM source: {src.isotope}")
    
        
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
            source_with_isotope.isotope = self.constants.get_isotope_by_name(source.isotope)
            sources_with_isotope.append(source_with_isotope)
        return sources_with_isotope


    @classmethod
    def from_dict(cls, dct):
        floor_plan = model_items.Floorplan.from_dict( dct[labels.FLOOR_PLAN] )
        dose_map = model_items.Dosemap.from_dict( dct[labels.DOSE_MAP] )
        
        shieldings = [model_items.Shielding.from_dict(item) for item in dct[labels.SHIELDINGS]]
        walls = [model_items.Wall.from_dict(item) for item in dct[labels.WALLS]]
        critical_points = [model_items.CriticalPoint.from_dict(item) for item in dct[labels.CRITICAL_POINTS]]
        sources_ct = [model_items.SourceCT.from_dict(item) for item in dct[labels.SOURCES_CT]]
        sources_nm = [model_items.SourceNM.from_dict(item) for item in dct[labels.SOURCES_NM]]
        sources_xray = [model_items.SourceXray.from_dict(item) for item in dct[labels.SOURCES_XRAY]]
                
        return cls(floor_plan, dose_map, shieldings, walls, critical_points, sources_ct, sources_nm, sources_xray)

    def to_dict(self):
        floor_plan = self.floor_plan.to_dict()
        dose_map = self.dose_map.to_dict()
        
        shieldings = [shielding.to_dict() for shielding in self.shieldings]
        walls = [wall.to_dict() for wall in self.walls]        
        critical_points = [critical_point.to_dict() for critical_point in self.critical_points]
                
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
