from abc import ABC, abstractmethod

from typing import List


class Isotope:
    Name: str
    H10: float
    Labda: float
    Energy: dict

    def __init__(self, name, h10, labda, energy):
        self.Name = name
        self.H10 = h10
        self.Labda = labda
        self.Energy = energy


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

    def __init__(self, name, isotope, activity, duration, applyDecayCorrection, quantity, location):
        self.Name = name
        self.Isotope = isotope
        self.Activity = activity
        self.Duration = duration
        self.ApplyDecayCorrection = applyDecayCorrection
        self.Quantity = quantity
        self.Location = location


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

