import numpy as np


### Isotopes and BaseMaterials are read-only, defined in constants
class Isotope:
    def __init__(self, dct):
        self.Name = dct["Name"]
        self.Halflife_value = dct["Half-life"].split(" ")[0]
        self.Halflife_units = dct["Half-life"].split(" ")[1]        
        self.SelfShieldingOptions = dct["Self shielding options"]
        
        halflife_to_seconds = {
            "seconds": 1,
            "minutes": 60,
            "hours": 3600,
            "days": 24 * 3600,
            "years": 24 * 3600 * 365.2425,
        }[self.Halflife_units.lower()]
        
        self.Lambda = np.log(2) / (float(self.Halflife_value) * halflife_to_seconds)


class BaseMaterial:
    def __init__(self, name=None):
        self.name = name
    
    @classmethod
    def from_dict(cls, dct):
        name = dct["Name"]
        return cls(name=name)
    


class BaseMaterials:
    def __init__(self, materials = None):
        self.materials = materials
        
    @classmethod
    def from_list(cls, lst):
        return cls(materials = [BaseMaterial.from_dict(dct) for dct in lst])
        
###



class Shielding:
    Name: str
    Color: str
    Linewidth: float
    Materials: []

    _NameKey = "Name"
    _ColorKey = "color"
    _LinewidthKey = "linewidth"
    _MaterialsKey = "Materials"
    _BaseMaterialKey = "BaseMaterial"
    _ThicknessKey = "Thickness [cm]"

    def __init__(self, dct, basematerials):
        self.read_dict(dct, basematerials)

    def read_dict(self, dct, basematerials):
        self.Name = dct[self._NameKey]
        self.Color = dct[self._ColorKey]
        self.Linewidth = dct[self._LinewidthKey]
        self.Materials = []
        for material in dct[self._MaterialsKey]:
            mat = material[self._BaseMaterialKey]
            basemat = basematerials[mat]
            thickness = material[self._ThicknessKey]
            self.Materials.append([basemat, thickness])

    def write_dict(self):
        materials = []
        for bm, thck in self.Materials:
            materials.append({
                self._BaseMaterialKey: bm.Name,
                self._ThicknessKey: thck,
            })

        dct = {
            self._NameKey: self.Name,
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
        self.Shielding = shieldings[dct[self._ShieldingKey]]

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
    OccupancyFactor: float

    def __init__(self, dict_critical_points):
        self.read_dict(dict_critical_points)
        self.Value = None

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

    _NameKey = "Name"
    _PositionKey = "Position"



class Nuclear(ISource):
    Isotope: Isotope
    SelfShielding: str
    Activity: float
    Duration: float
    ApplyDecayCorrection = None
    BiologicalHalflifeHours: float
    ApplyBiologicalDecay: bool

    _IsotopeKey = "Isotope"
    _SelfShieldingKey = "Self shielding"
    _ActivityKey = "Activity [MBq]"
    _DecayCorrectionKey = "Decay correction"
    _BiologicalHalflifeHoursKey = "Biological half-life [h]"
    _ApplyBiologicalDecayKey = "Apply biological decay"
    _DurationKey = "Duration [h]"
    _QuantityKey = "Number of exams"

    def __init__(self, dct, isotopes):
        self.read_dict(dct, isotopes)


    def time_integrated_activity(self):
        if self.ApplyDecayCorrection:
            lambda_hour = self.Isotope.Lambda * 3600
            
            if self.ApplyBiologicalDecay:
                lambda_hour += np.log(2) / float(self.BiologicalHalflifeHours)
            
            # Integrate A dt from time 0->T  ->  A/lambda [1 - Exp(-lambda T)]  / (3600 sec/hour)
            TAC = self.Activity / lambda_hour * (1 - np.exp(-lambda_hour * self.Duration))
        else:
            TAC = self.Activity * self.Duration
        return TAC


    def read_dict(self, dct, isotopes):
        self.Name = dct[self._NameKey]
        self.Position = dct[self._PositionKey]
        self.Quantity = dct[self._QuantityKey]
        self.Isotope = isotopes[dct[self._IsotopeKey]]
        self.SelfShielding = dct[self._SelfShieldingKey]
        self.Activity = dct[self._ActivityKey]
        self.Duration = dct[self._DurationKey]
        self.ApplyDecayCorrection = dct[self._DecayCorrectionKey]
        self.ApplyBiologicalDecay = dct[self._ApplyBiologicalDecayKey]
        self.BiologicalHalflifeHours = dct[self._BiologicalHalflifeHoursKey]

    def write_dict(self):
        dct = {
            self._NameKey: self.Name,
            self._PositionKey: self.Position,
            self._QuantityKey: self.Quantity,
            self._IsotopeKey: self.Isotope.Name,
            self._SelfShieldingKey: self.SelfShielding,
            self._ActivityKey: self.Activity,
            self._DurationKey: self.Duration,
            self._DecayCorrectionKey: self.ApplyDecayCorrection,
            self._ApplyBiologicalDecayKey: self.ApplyBiologicalDecay,
            self._BiologicalHalflifeHoursKey: self.BiologicalHalflifeHours,
        }
        return dct

    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class Xray(ISource):
    kVp: float
    DAP: float

    _kVpKey = "kVp"
    _DAPKey = "DAP [Gycm2]"
    _QuantityKey = "Number of exams"

    def __init__(self, dct):
        self.read_dict(dct)

    def init_values(self, name, DAP, quantity, kVp, position):
        self.Name = name
        self.DAP = DAP
        self.Quantity = quantity
        self.kVp = kVp
        self.Position = position

    def read_dict(self, dct):
        self.Name = dct[self._NameKey]
        self.Position = dct[self._PositionKey]
        self.Quantity = dct[self._QuantityKey]
        self.kVp = dct[self._kVpKey]
        self.DAP = dct[self._DAPKey]

    def write_dict(self):
        dct = {
            self._NameKey: self.Name,
            self._kVpKey: self.kVp,
            self._DAPKey: self.DAP,
            self._QuantityKey: self.Quantity,
            self._PositionKey: self.Position,
        }
        return dct

    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class CT(ISource):
    kVp: float
    DLP: float
    BodyPart: str

    _kVpKey = "kVp"
    _DLPKey = "DLP [Gycm]"
    _BodyPartKey = "Body part"
    _QuantityKey = "Number of exams"

    def __init__(self, dct):
        self.read_dict(dct)

    def init_values(self, name, bodypart, DLP, quantity, kVp, position):
        self.Name = name
        self.BodyPart = bodypart
        self.DLP = DLP
        self.Quantity = quantity
        self.kVp = kVp
        self.Position = position

    def read_dict(self, dct):
        self.Name = dct[self._NameKey]
        self.Position = dct[self._PositionKey]
        self.Quantity = dct[self._QuantityKey]
        self.BodyPart = dct[self._BodyPartKey]
        self.kVp = dct[self._kVpKey]
        self.DLP = dct[self._DLPKey]

    def write_dict(self):
        dct = {
            self._NameKey: self.Name,
            self._kVpKey: self.kVp,
            self._DLPKey: self.DLP,
            self._BodyPartKey: self.BodyPart,
            self._QuantityKey: self.Quantity,
            self._PositionKey: self.Position,
        }
        return dct

    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])
