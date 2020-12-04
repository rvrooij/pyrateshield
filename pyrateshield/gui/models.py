from abc import ABC, abstractmethod


class Isotope():
    Name: str
    H10: float
    Lambda: float
    Energy_Abundance: list
    
    _H10Key = "h(10) [uSv/h per MBq/m^2]"    
    _LambdaKey = "Lambda [s^-1]"    
    _EnergyKey = "Energy [keV]"
    _AbundanceKey = "Abundance"

    def __init__(self, dct):
        self.read_dict(dct)

    def read_dict(self, dct):     
        self.Name = dct["Name"]       
        self.H10 = dct.get(self._H10Key, "Unspecified")
        self.Lambda = dct[self._LambdaKey]
        self.Energy_Abundance = list(zip(dct[self._EnergyKey], dct[self._AbundanceKey]))

    def write_dict(self):
        energies, abundances = zip(*self.Energy_Abundance)
        dct ={
            "Name": self.Name,
            self._H10Key: self.H10,
            self._LambdaKey: self.Lambda,
            self._EnergyKey: energies,
            self._AbundanceKey: abundances,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class BaseMaterial:
    Name: str
    Material: str
    Density: float
    
    _MaterialKey = "Material"
    _DensityKey = "Density [g/cm^3]"
    
    def __init__(self, dct):
        self.read_dict(dct)
    
    def read_dict(self, dct):
        self.Name = dct["Name"]
        self.Material = dct[self._MaterialKey]
        self.density = dct[self._DensityKey]
    
    def write_dict(self):
        dct = {
            "Name": self.Name,
            self._MaterialKey: self.Material,
            self._DensityKey: self.density,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class Shielding:
    Name: str
    Color: str
    Linewidth: float
    Materials: []
    
    _ColorKey = "color"
    _LinewidthKey = "linewidth"
    _MaterialsKey = "Materials"
    _BaseMaterialKey = "BaseMaterial"
    _ThicknessKey = "Thickness [cm]"
    
    def __init__(self, dct, basematerials):
        self.read_dict(dct, basematerials)
        
    def read_dict(self, dct, basematerials):
        self.Name = dct["Name"]
        self.Color = dct[self._ColorKey]
        self.Linewidth = dct[self._LinewidthKey]
        self.Materials = []
        for material in dct[self._MaterialsKey]:
            basemat = basematerials[ material[self._BaseMaterialKey] ]
            thickness = material[self._ThicknessKey]
            self.Materials.append( [basemat, thickness] )
    
    def write_dict(self):
        materials = []
        for bm, thck in self.Materials:
            materials.append({
                self._BaseMaterialKey: bm.Name, 
                self._ThicknessKey: thck,
            })
            
        dct = {
            "Name": self.Name,
            self._ColorKey: self.Color,
            self._LinewidthKey: self.Linewidth,
            self._MaterialsKey: materials,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class Wall:
    Shielding: Shielding
    Vertices: [[float, float], [float, float]]
    
    _ShieldingKey = "Shielding"
    _VerticesKey = "Vertices"
    
    def __init__(self, dct, shieldings):
        self.read_dict(dct, shieldings)
        
    def read_dict(self, dct, shieldings):
        self.Vertices = dct[self._VerticesKey]
        self.Shielding = shieldings[ dct[self._ShieldingKey] ]
    
    def write_dict(self):
        dct = {
            self._ShieldingKey: self.Shielding.Name,
            self._VerticesKey: self.Vertices,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class CriticalPoint:
    Name: str
    Position: [int]
    Color: str
    Size: float
    OccupancyFactor: float

    def __init__(self, dict_critical_points):
        self.read_dict(dict_critical_points)

    def read_dict(self, dict_critical_points):
        self.Name = dict_critical_points["Name"]
        self.OccupancyFactor = dict_critical_points["Occupancy Factor"]
        self.Position = dict_critical_points["Position"]

    def write_dict(self):
        critical_point_dict = {
            "Name": self.Name,
            "Occupancy Factor": self.OccupancyFactor,
            "Position": [self.Position[0], self.Position[1]]
        }
        return critical_point_dict


class ISource:
    Name: str
    Position: [int]
    Quantity: float
    
    _PositionKey = "Position"

    @abstractmethod
    def get_dose(self):
        pass

    def get_type(self):
        if isinstance(self, Nuclear):
            return "Nuclear"
        if isinstance(self, CT):
            return "CT"
        if isinstance(self, Xray):
            return "Xray"


class Nuclear(ISource):
    Isotope: Isotope
    Activity: float #MBq
    Duration: float #In hours
    ApplyDecayCorrection = None
    
    _IsotopeKey = "Isotope"
    _ActivityKey = "Activity [MBq]"
    _DecayCorrectionKey = "Decay correction"
    _DurationKey = "Duration [h]"
    _QuantityKey = "Thickness [cm]"    

    def __init__(self, dct, isotopes):
        self.read_dict(dct, isotopes)
        
    def get_dose(self):
        pass
        
    def read_dict(self, dct, isotopes):
        self.Name = dct["Name"]
        self.Isotope = isotopes[ dct[self._IsotopeKey] ]
        self.Position = dct[self._PositionKey]
        self.Quantity = dct[self._QuantityKey]        
        self.Activity = dct[self._ActivityKey]
        self.Duration = dct[self._DurationKey]
        self.ApplyDecayCorrection = dct[self._DecayCorrectionKey]
        
    def write_dict(self):
        dct = {
            "Name": self.Name,
            self._IsotopeKey: self.Isotope.Name,
            self._ActivityKey: self.Activity,
            self._DurationKey: self.Duration,
            self._QuantityKey: self.Quantity,
            self._DurationKey: self.Duration,
            self._DecayCorrectionKey: self.ApplyDecayCorrection,
            self._PositionKey: self.Position,
        }
        return dct        
    
    def write_dict(self):
        materials = []
        for bm, thck in self.Materials:
            materials.append({
                self._BaseMaterialKey: bm.Name, 
                self._ThicknessKey: thck,
            })
            
        dct = {
            "Name": self.Name,
            self._ColorKey: self.Color,
            self._LinewidthKey: self.Linewidth,
            self._MaterialsKey: materials,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class Xray(ISource):
    kVp: float
    DAP: float #gycm2
    DAPKey = "DAP [Gycm2]"

    def get_dose(self):
        pass

    def read_dict(self, xray_dictionary):
        self.Name = xray_dictionary["Name"]
        self.DAP = xray_dictionary["DAP [Gycm2]"]
        self.Quantity = xray_dictionary[QUANTITY]
        self.kVp = xray_dictionary["kVp"]
        self.Position = xray_dictionary["Position"]

    def write_dict(self):
        dict_xray = {
            "Name": self.Name,
            self.DAPKey: self.DAP,
            QUANTITY: self.Quantity,
            "kVp": self.kVp,
            "Position": [self.Position[0],self.Position[1]]
        }
        return dict_xray

    def __init__(self, xray_dictionary):
        self.read_dict(xray_dictionary)


class CT(ISource):
    kVp: float
    """String, or enum? 1 head, 2 body, 3 etc..."""
    Bodypart: "Head"
    DLP: float #gycm
    DLPKey = "DLP [Gycm]"

    def get_dose(self):
        pass

    def __init__(self, dict_CT_sources):
        self.read_dict(dict_CT_sources)

    def read_dict(self, dict_CT_sources):
        self.Name = dict_CT_sources["Name"]
        self.Bodypart = dict_CT_sources["Body part"]
        self.DLP = dict_CT_sources[self.DLPKey]
        self.Quantity = dict_CT_sources[QUANTITY]
        self.kVp = dict_CT_sources["kVp"]
        self.Position = dict_CT_sources["Position"]

    def write_dict(self):
        CT_dict= {
            "Name": self.Name,
            "Body part": self.Bodypart,
            self.DLPKey: self.DLP,
            QUANTITY: self.Quantity,
            "kVp": self.kVp,
            "Position": [self.Position[0],self.Position[1]]
        }

        return CT_dict

