from abc import ABC, abstractmethod

from typing import List


"""class DictClass(abs):

    @abstractmethod
    def read_yaml(self, yamlfile):
        pass

    @abstractmethod
    def write_dict(self):
        pass:"""


class Isotope():
    Name: str
    """h(10) [uSv/h per MBq/m^2]"""


    H10: float
    Labda: float
    Energy_Abundance: dict

    def __init__(self, name, h10, labda, energy_abundance):
        self.Name = name
        self.H10 = h10
        self.Labda = labda
        self.Energy_Abundance = energy_abundance

    def read_yaml(self, yamlfile):
        pass

    def write_dict(self):
        pass


class CompositeMaterial:
    MaterialList = []
    Name: str
    Color: str = "White"

    def __init__(self, materials, name):
        self.MaterialList = materials
        self.Name = name


class SingleMaterial(CompositeMaterial):
    Thickness: float
    Density: float
    MaterialType: str

    def __init__(self, name, thickness, density, materialType):
        self.Name = name
        self.Thickness = thickness
        self.Density = density
        self.MaterialType = materialType
        self.MaterialList = []


class Wall:
    Material: CompositeMaterial
    Enabled: bool = True
    Vertices: List[int] = [None]

    def __init__(self, compositematerial, vertices):
        self.Material = compositematerial
        self.Vertices = vertices


class IPoint(ABC):
    Name: str
    Location: List[int]
    Color: str
    Size: float


class CriticalPoint(IPoint):
    OccupancyFactor: float

    def __init__(self, name, occupancyfactor, location):
        self.Name = name
        self.OccupancyFactor = occupancyfactor
        self.Location = location


class ISource(IPoint):
    Quantity: float

    @abstractmethod
    def getDose(self):
        pass


class RadioactiveMaterial(ISource):
    Isotope: Isotope
    Activity: float
    """In hours"""
    Duration: float
    ApplyDecayCorrection: bool

    def getDose(self):
        pass

    """def __init__(self, name, isotope, activity, duration, applyDecayCorrection, quantity, location):
        self.Name = name
        self.Isotope = isotope
        self.Activity = activity
        self.Duration = duration
        self.ApplyDecayCorrection = applyDecayCorrection
        self.Quantity = quantity
        self.Location = location"""

    def __init__(self, YamlNuclearSources):
        self.read_yaml(YamlNuclearSources)

    def read_yaml(self, YamlNuclearSources):
        self.Name = YamlNuclearSources["Name"]
        self.Isotope = YamlNuclearSources.get('Isotope')
        self.Activity = YamlNuclearSources.get('Activity [MBq]')
        self.Duration = YamlNuclearSources.get('Duration [h]')
        self.Applydecaycorrection = YamlNuclearSources.get('Decay correction')
        self.Quantity = YamlNuclearSources.get('Number of Exams')
        self.Location = [YamlNuclearSources.get('x [cm]'), YamlNuclearSources.get('y [cm]')]

    @todo
    def write_dict(self):
        return dict


class Xray(ISource):
    kVp: float
    DAP: float

    def getDose(self):
        pass

    def __init__(self, name, dap, kvp, quantity, location):
        self.Name = name
        self.DAP = dap
        self.kVp = kvp
        self.Quantity = quantity
        self.Location = location


class CT(ISource):
    kVp: float
    """String, or enum? 1 head, 2 body, 3 etc..."""
    Bodypart: "Head"
    DLP: float

    def getDose(self):
        pass

    def __init__(self, name, dlp, kvp, bodypart, quantity, location):
        self.Name = name
        self.DLP = dlp
        self.kVp = kvp
        self.Quantity = quantity
        self.Location = location
        self.Bodypart = bodypart
