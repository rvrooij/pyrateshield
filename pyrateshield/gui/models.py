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
    H10Key = "h(10) [uSv/h per MBq/m^2]"
    Labda: float # s^-1
    LabdaKey = "labda [s^-1]"
    Energy_Abundance: dict
    EnergyKey = "Energy [keV]"
    AbundanceKey = "Abundance"
    IsoDict : dict

    def __init__(self, isotope_dict):
        self.IsoDict = isotope_dict
        self.read_dict(isotope_dict)

    def read_dict(self, isotope_dict):
        for isotope_name, isotope_values in isotope_dict.items():
            self.Name = isotope_name
            self.H10 = isotope_values.get(self.H10Key, "No h10 given")
            self.Labda = isotope_values.get(self.LabdaKey, "No Labda")
            self.Energy_Abundance = dict(
                zip(isotope_values.get(self.EnergyKey, "No Energy given"), isotope_values.get(self.AbundanceKey, "No Abundance Given")))

    def write_dict(self):
        EnergyList = []
        AbundanceList = []
        for Energy, Abundance in self.Energy_Abundance.items():
            EnergyList.append(Energy)
            AbundanceList.append(Abundance)
        isotope_dict ={
            self.Name: {
                self.H10Key: self.H10,
                self.LabdaKey: self.Labda,
                self.EnergyKey: EnergyList,
                self.AbundanceKey: AbundanceList
            }
        }
        return isotope_dict


class CompositeMaterial:
    MaterialList = []
    Name: str
    Color: str = "White"

    def __init__(self, materials, name):
        self.MaterialList = materials
        self.Name = name


class SingleMaterial(CompositeMaterial):
    Thickness: float
    Density: float # g/cm^3
    MaterialType: str
    DensityKey = "Density [g/cm^3]"

    def __init__(self, material_dict):
        self.read_dict(material_dict)

    def read_dict(self, material_dict):
        self.Name = material_dict["Name"]
        self.MaterialType = material_dict["Material"]
        self.Thickness = material_dict["Thickness [cm]"]
        self.Density = None

    def write_dict(self):
        material_dict = {
            "Name": self.Name,
            "Material": self.MaterialType,
            "Thickness [cm]": self.Thickness
        }
        base_dict = {
            "Name": self.MaterialType,
            self.DensityKey : self.Density
        }
        return material_dict, base_dict


class Wall:
    Material: CompositeMaterial
    Enabled: bool = True
    Vertices: List[int] = [None]
    Units : str
    Name : str

    def __init__(self, wall_dict):
        self.read_dict(wall_dict)

    def read_dict(self, wall_dict):
        self.Material = wall_dict["Shielding"]
        self.Vertices = wall_dict["Vertices"]
        self.Units = wall_dict["Units"]
        self.Name = wall_dict["Name"]

    def write_dict(self):
        wall_dict = {
            "Name": self.Name,
            "Units": self.Units,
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
        self.Location = [dict_critical_points[X], dict_critical_points[Y]]

    def write_dict(self):
        critical_point_dict = {
            "Name": self.Name,
            "Occupancy Factor": self.OccupancyFactor,
            X: self.Location[0],
            Y: self.Location[1]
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
    Apply_Decay_Correction: bool = True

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
        self.Location = [dict_nuclear_source.get(X), dict_nuclear_source.get(Y)]

    def write_dict(self):
        nuclear_source_dict={
            "Name": self.Name,
            "Isotope": self.Isotope,
            "Activity [MBq]": self.Activity,
            "Decay Correction": self.Apply_Decay_Correction,
            "Duration [h]": self.Duration,
            QUANTITY: self.Quantity,
            X: self.Location[0],
            Y: self.Location[1]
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
        self.Location = [xray_dictionary[X], xray_dictionary[Y]]

    def write_dict(self):
        dict_xray = {
            "Name": self.Name,
            self.DAPKey: self.DAP,
            QUANTITY: self.Quantity,
            "kVp": self.kVp,
            X: self.Location[0],
            Y: self.Location[1]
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
        self.Location = [dict_CT_sources[X], dict_CT_sources[Y]]

    def write_dict(self):
        CT_dict= {
            "Name": self.Name,
            "Body part": self.Bodypart,
            self.DLPKey: self.DLP,
            QUANTITY: self.Quantity,
            "kVp": self.kVp,
            X: self.Location[0],
            Y: self.Location[1]
        }

        return CT_dict

