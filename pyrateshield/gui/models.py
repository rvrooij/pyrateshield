from abc import ABC, abstractmethod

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

    def __init__(self, thickness, density, materialType):
        self.Thickness = thickness
        self.Density = density
        self.MaterialType = materialType
        self.MaterialList = []


class Wall:
    Material: CompositeMaterial
    Enabled: bool = True
    Vertices: list[int]

    def __init__(self, compositematerial, vertices):
        self.Material = compositematerial
        self.Vertices = vertices


class IPoint(ABC):
    Name: str
    Location: list[int]
    Color: str
    Size: float


class CriticalPoint(IPoint):
    OccupancyFactor: float

    def __init__(self, name):
        self.Name = name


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

    def __init__(self, name, isotope, activity, duration, applyDecayCorrection):
        self.Name = name
        self.Isotope = isotope
        self.Activity = activity
        self.Duration = duration
        self.ApplyDecayCorrection = applyDecayCorrection


class Xray(ISource):
    kVp: float
    DAP: float

    def getDose(self):
        pass

    def __init__(self, name, dap, kvp):
        self.Name = name
        self.DAP = dap
        self.kVp = kvp


class CT(ISource):
    kVp: float
    """String, or enum? 1 head, 2 body, 3 etc..."""
    Bodypart: "Head"
    DLP: float

    def getDose(self):
        pass

    def __init__(self, name, dlp, kvp):
        self.Name = name
        self.DLP = dlp
        self.kVp = kvp


class Isotope:
    Name: str
    h10: float
    labda: float
    Energy: dict

