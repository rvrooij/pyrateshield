from abc import ABC, abstractmethod

from typing import List

#YamlKeys global
X = "x [cm]"
Y = "y [cm]"
QUANTITY = "Number of exams"

"""class DictClass(abs):

    @abstractmethod
    def read_dict(self, isotope_dict):
        pass

    @abstractmethod
    def write_dict(self):
        pass:"""


class Isotope():
    Name: str
    H10: float # uSv/h per MBq/m^2
    Lambda: float # s^-1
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



class Material:
    Thickness: float
    Density: float # g/cm^3
    MaterialType: BaseMaterial
    Color = ''
    linewidth:float

    def __init__(self, material_dict):
        self.read_dict(material_dict)

    def read_dict(self, material_dict):
        self.Name = material_dict["Name"]
        self.Color = material_dict["color"]
        self.linewidth = material_dict["linewidth"]
        for material in material_dict["material_list"]:
            basematerial = BaseMaterial(material["Material"], material["Thickness [cm]"])
            self.MaterialList.append(basematerial)

    def write_dict(self):

        base_materials = []
        for material in self.MaterialList:
            matdict = {
                "Material": material.Name,
                "Thickness [cm]": material.Thickness
            }
            base_materials.append(matdict)

        material_dict = {
            "Name": self.Name,
            "color": self.Color,
            "linewidth": self.linewidth,
            "material_list": base_materials
        }
        print(material_dict)
        return material_dict


class Shielding:
    Materials: [Material] = []
    Name: str
    Color: str

    def __init__(self, materials, name):
        self.MaterialList = materials
        self.Name = name
        
class Wall:
    Shielding: Shielding
    Enabled: bool = True
    Vertices: List[int] = [None]
    Units : str
    Name : str

    def __init__(self, wall_dict):
        self.read_dict(wall_dict)

    def read_dict(self, wall_dict):
        self.Material = wall_dict["Shielding"]
        self.Vertices = wall_dict["Vertices"]
        self.Name = wall_dict["Name"]

    def write_dict(self):
        wall_dict = {
            "Name": self.Name,
            "Shielding": self.Material,
            "Vertices": self.Vertices
        }
        return wall_dict

class IPoint(ABC):
    Name: str
    Location: List[int]
    Color: str
    Size: float


class CriticalPoint(IPoint):
    OccupancyFactor: float

    def __init__(self, dict_critical_points):
        self.read_dict(dict_critical_points)

    def read_dict(self, dict_critical_points):
        self.Name = dict_critical_points["Name"]
        self.OccupancyFactor = dict_critical_points["Occupancy Factor"]
        self.Location = dict_critical_points["Position"]

    def write_dict(self):
        critical_point_dict = {
            "Name": self.Name,
            "Occupancy Factor": self.OccupancyFactor,
            "Position": [self.Location[0], self.Location[1]]
        }
        return critical_point_dict

class ISource(IPoint):
    Quantity: float

    @abstractmethod
    def get_dose(self):
        pass

    def get_type(self):
        if isinstance(self, RadioactiveMaterial):
            return "NM"
        if isinstance(self, CT):
            return "CT"
        if isinstance(self, Xray):
            return "Xray"


class RadioactiveMaterial(ISource):
    Isotope: Isotope
    Activity: float #MBq
    Duration: float #In hours
    Apply_Decay_Correction = None

    def get_dose(self):
        pass

    def __init__(self, dict_nuclear_source):
        self.read_dict(dict_nuclear_source)

    def read_dict(self, dict_nuclear_source):
        self.Name = dict_nuclear_source["Name"]
        self.Isotope = dict_nuclear_source.get('Isotope')
        self.Activity = dict_nuclear_source.get('Activity [MBq]')
        self.Apply_Decay_Correction = dict_nuclear_source.get('Decay correction')
        self.Duration = dict_nuclear_source.get('Duration [h]')
        self.Quantity = dict_nuclear_source.get(QUANTITY)
        self.Location = dict_nuclear_source["Position"]

    def write_dict(self):
        nuclear_source_dict={
            "Name": self.Name,
            "Isotope": self.Isotope,
            "Activity [MBq]": self.Activity,
            "Decay correction": self.Apply_Decay_Correction,
            "Duration [h]": self.Duration,
            QUANTITY: self.Quantity,
            "Position": self.Location
        }
        return nuclear_source_dict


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
        self.Location = xray_dictionary["Position"]

    def write_dict(self):
        dict_xray = {
            "Name": self.Name,
            self.DAPKey: self.DAP,
            QUANTITY: self.Quantity,
            "kVp": self.kVp,
            "Position": [self.Location[0],self.Location[1]]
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
        self.Location = dict_CT_sources["Position"]

    def write_dict(self):
        CT_dict= {
            "Name": self.Name,
            "Body part": self.Bodypart,
            self.DLPKey: self.DLP,
            QUANTITY: self.Quantity,
            "kVp": self.kVp,
            "Position": [self.Location[0],self.Location[1]]
        }

        return CT_dict

