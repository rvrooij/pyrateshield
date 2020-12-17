from abc import ABC, abstractmethod
import numpy as np

class BaseMaterial:
    Name: str
    Material: str
    Density: float
    
    _NameKey = "Name"
    _MaterialKey = "Material"
    _DensityKey = "Density [g/cm^3]"
    
    def __init__(self, dct):
        self.read_dict(dct)
    
    def read_dict(self, dct):
        self.Name = dct[self._NameKey]
        self.Material = dct[self._MaterialKey]
        self.Density = dct[self._DensityKey]
    
    def write_dict(self):
        dct = {
            self._NameKey: self.Name,
            self._MaterialKey: self.Material,
            self._DensityKey: self.Density,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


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
            self._NameKey: self.Name,
            self._ColorKey: self.Color,
            self._LinewidthKey: self.Linewidth,
            self._MaterialsKey: materials,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class Wall:
    Name: str
    Shielding: Shielding
    Vertices: [[float, float], [float, float]]

    _NameKey = "Name"
    _ShieldingKey = "Shielding"
    _VerticesKey = "Vertices"
    
    def __init__(self, dct, shieldings):
        self.read_dict(dct, shieldings)
        
    def read_dict(self, dct, shieldings):
        self.Name = "Wall"
        self.Vertices = dct[self._VerticesKey]
        self.Shielding = shieldings[ dct[self._ShieldingKey] ]
    
    def write_dict(self):
        dct = {
            self._NameKey: self.Name,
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
    Type: str
    
    _NameKey = "Name"
    _PositionKey = "Position"

    @abstractmethod
    def get_dose(self):
        pass


class Isotope:
    Name: str
    H10: float
    Lambda: float
    Energy_Abundance: list
    
    _NameKey = "Name"
    _H10Key = "h(10) [uSv/h per MBq/m^2]"    
    _LambdaKey = "Lambda [s^-1]"    
    _EnergyKey = "Energy [keV]"
    _AbundanceKey = "Abundance"

    def __init__(self, dct):
        self.read_dict(dct)

    def read_dict(self, dct):     
        self.Name = dct[self._NameKey]       
        self.H10 = dct.get(self._H10Key, "Unspecified")
        self.Lambda = dct[self._LambdaKey]
        self.Energy_Abundance = list(zip(dct[self._EnergyKey], dct[self._AbundanceKey]))

    def write_dict(self):
        energies, abundances = zip(*self.Energy_Abundance)
        dct ={
            self._NameKey: self.Name,
            self._H10Key: self.H10,
            self._LambdaKey: self.Lambda,
            self._EnergyKey: energies,
            self._AbundanceKey: abundances,
        }
        return dct
    
    def __str__(self):        
        return "\n".join([f"{k}: {v}" for k, v in self.write_dict().items()])


class Nuclear(ISource):
    Isotope: Isotope
    Activity: float
    Duration: float
    ApplyDecayCorrection = None
    SelfAbsorption: float = 0
    BiologicalLambda: float = 0
    
    _IsotopeKey = "Isotope"
    _ActivityKey = "Activity [MBq]"
    _DecayCorrectionKey = "Decay correction"
    _DurationKey = "Duration [h]"
    _QuantityKey = "Number of exams"    

    def __init__(self, dct, isotopes):
            self.read_dict(dct, isotopes)
        
    def get_dose(self):
        if self.ApplyDecayCorrection:
            # Integrate A dt from time 0->T  ->  A/lambda [1 - Exp(-lambda T)]  / (3600 sec/hour)
            MBq_hours = self.Activity/(self.Isotope.Lambda+self.BiologicalLambda) \
                        * (1-np.exp(-(self.Isotope.Lambda+self.BiologicalLambda) * self.Duration * 3600)) / 3600
        else:
            MBq_hours = self.Activity * self.Duration            
        return MBq_hours * self.Isotope.H10 * (1-self.SelfAbsorption)

    def init_values(self, name, isotope, position, activity, quantity, duration, applydecaycorrection):
        self.Name = name
        self.Isotope = isotope
        self.Activity = activity
        self.Quantity = quantity
        self.Duration = duration
        self.Position = position
        self.ApplyDecayCorrection = applydecaycorrection
        
    def read_dict(self, dct, isotopes):
        self.Name = dct[self._NameKey]
        self.Isotope = isotopes[ dct[self._IsotopeKey] ]
        self.Position = dct[self._PositionKey]
        self.Quantity = dct[self._QuantityKey]        
        self.Activity = dct[self._ActivityKey]
        self.Duration = dct[self._DurationKey]
        self.ApplyDecayCorrection = dct[self._DecayCorrectionKey]
        
    def write_dict(self):
        dct = {
            self._NameKey: self.Name,
            self._IsotopeKey: self.Isotope.Name,
            self._ActivityKey: self.Activity,
            self._DurationKey: self.Duration,
            self._QuantityKey: self.Quantity,
            self._DurationKey: self.Duration,
            self._DecayCorrectionKey: self.ApplyDecayCorrection,
            self._PositionKey: self.Position,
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
        
    def get_dose(self):
        return None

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

    def get_dose(self):
        return None
        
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

