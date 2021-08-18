from pyrateshield import model_items
from pyrateshield import labels
import pyrateshield.quickmap.dosemap
import pyshield



# CHANGELOG

"""
16/08 Marcel: line length 79 chars according to PEP8
"""
PYSHIELD = 'pyshield'
QUICKMAP = 'quickmap'

class Plotstyle:
    #TODO moet vanuit yaml of gui geinitialiseerd worden. In model_items zetten?
    ColorMapName = "jet"
    ColorMapMin = 0.1
    ColorMapMax = 10
    ColorMapAlpha = 0.5
    ColorMapAlphaGradient = True
    ColorMapAlphaLogScale = True
    ContourLines = [
        [0.1, "black", "dotted", 1.5],
        [0.3, "black", "dashed", 1.5],
        [1.0, "darkred", "solid", 1.5],
        [3.0, "black", "dashdot", 1.5],
    ]
    DisplayUnits = "mSv"
    ColorbarTicks = [0.01, 0.1, 0.2, 0.5, 1, 2, 10, 100]
    Legend = True


class Model:
    _floor_plan = None
    _engines = [PYSHIELD, QUICKMAP]
    def __init__(self, floor_plan=None, dose_map=None, shieldings=None, 
                 walls=None, critical_points=None, sources_ct=None, 
                 sources_nm=None, sources_xray=None, selected_engine=None):        
        
        # create empty model possibility for gui
        if floor_plan is None:
            floor_plan = model_items.Floorplan()
        if dose_map is None:
            dose_map = model_items.Dosemap()
        if shieldings is None:
            shieldings = []
        if walls is None:
            walls = []
        if critical_points is None:
            critical_points = []
        if sources_ct is None:
            sources_ct = []
        if sources_nm is None:
            sources_nm = []
        if sources_xray is None:
            sources_xray = []
        if selected_engine is None:
            self.selected_engine = QUICKMAP
        
        self.constants = model_items.Constants()
        self.plot_style = Plotstyle()
        
        self.floor_plan = floor_plan
        self.dose_map = dose_map
        
        self.shieldings = shieldings
        self.walls = walls
        self.critical_points = critical_points
        
        self.sources_nm = sources_nm
        self.sources_ct = sources_ct
        self.sources_xray = sources_xray

    def match_extent_to_floor_plan(self):
        self.dose_map.extent = self.floor_plan.extent
        
    def get_dose_map(self):
        if self.selected_engine == PYSHIELD:
            return self.get_pyshield_dose_map()
        elif self.selected_engine == QUICKMAP:
            return self.get_quickmap_dose_map()
        
    def get_pyshield_dose_map(self):
        sources = pyshield.Sources.from_pyrateshield(self)
        dosemap = sources.dose_map
        
        dosemap += self.get_quickmap_dose_map(self.sources_ct + 
                                              self.sources_xray)
        return dosemap
    
    
    def get_quickmap_dose_map(self, sources=None, mp=True):
        if sources is None:
            sources = self.sources_nm + self.sources_ct + self.sources_xray
        return pyrateshield.quickmap.dosemap.get_dosemap(self, sources, mp) * 1E-3 # Convert from uSv to mSv
        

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
        
        for wall in self.walls:
            if wall.shielding not in shielding_names:
                raise ValueError("Undefined shielding name in wall: "
                                 f"{wall.shielding}")
        
        shielding_dict = self.shielding_dict
        materials_used = set(mat[0] for wall in self.walls 
                            for mat in shielding_dict[wall.shielding].materials)

        for source in self.sources_ct:
            params = [x for x in self.constants.ct if x.kvp == source.kvp]
            if not len(params):
                raise ValueError(f"CT kVp value not supported:\n{source}")
            for mat in materials_used:
                if mat not in params[0].archer:
                    #TODO @Marcel: even bedenken wat we gaan doen in dit soort 
                    #gevallen. Wel accepteren denk ik, maar conservatief de
                    # transmissie op 1 zetten met een warning erbij?
                    raise ValueError("No CT transmission parameters "
                                     f"available for {source.kvp}kV in {mat}")
                                        

        for source in self.sources_xray:
            params = [x for x in self.constants.xray if x.kvp == source.kvp]
            if not len(params):
                raise ValueError(f"Xray kVp value not supported: {source}")
            for mat in materials_used:
                if mat not in params[0].archer:
                    raise ValueError("No Xray transmission parameters "
                                     f"available for {source.kvp}kV in {mat}")
        
    @property
    def shielding_dict(self):
        return {s.name: s for s in self.shieldings}
        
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
            
        selected_engine = dct.get(labels.SELECTED_ENGINE, None)
                
        return cls(floor_plan, dose_map, shieldings, walls, critical_points, 
                   sources_ct, sources_nm, sources_xray, selected_engine=selected_engine)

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
                labels.CRITICAL_POINTS:     critical_points,
                labels.SELECTED_ENGINE:     self.selected_engine}               

