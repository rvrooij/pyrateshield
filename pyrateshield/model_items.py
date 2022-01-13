import numpy as np

from pyrateshield import labels
from pyrateshield.modelitem import ModelItem

from pyrateshield.constants import Constants

CONSTANTS = Constants()

def ZERO_VERTICES():
    return [[0, 0], [0, 0]]

def ZERO_POSITION():
   return [0, 0]      

def EMPTY_MATERIALS():
    # default for shielding
    return [[labels.EMPTY_MATERIAL, 0], 
            [labels.EMPTY_MATERIAL, 0]]


    
class Shielding(ModelItem):
    default_name = 'Shielding'
    label = labels.SHIELDINGS

    _attr_dct = {
        "name": labels.NAME,
        "color": labels.COLOR,
        "linewidth": labels.LINEWIDTH,
        "materials": labels.MATERIALS,
        
    }
    
    _attr_defaults = {labels.NAME: default_name,
                      labels.COLOR: 'red',
                      labels.LINEWIDTH: 1,
                      labels.MATERIALS: EMPTY_MATERIALS}
                      
    
    @property
    def available_materials(self):
        return list(set([item.name for item in CONSTANTS.materials]))
    
    
class BiologicalClearance(ModelItem):
    default_name = 'Clearance Model'
    label = labels.BIOLOGICAL_CLEARANCE_MODEL
    
    _attr_dct = {
        "name": labels.NAME,
        'apply_fraction1': labels.APPLY_FRACTION1,
        'apply_fraction2': labels.APPLY_FRACTION2,
        "fraction1": labels.DECAY_FRACTION1,
        "fraction2": labels.DECAY_FRACTION2,
        "halflife1": labels.BIOLOGICAL_HALFLIFE1,
        'halflife2': labels.BIOLOGICAL_HALFLIFE2   
    }
    
    _attr_defaults = {labels.NAME: default_name,
                      labels.APPLY_FRACTION1: False,
                      labels.DECAY_FRACTION1: 0,
                      labels.BIOLOGICAL_HALFLIFE2: float('Inf'),
                      labels.APPLY_FRACTION2: False,
                      labels.DECAY_FRACTION2: 0,
                      labels.BIOLOGICAL_HALFLIFE1: float('Inf')}
    
    def __eq__(self, other):
        if isinstance(other, BiologicalClearance):
            eq = True
            for attr in self._attr_dct.keys():
                if attr == 'name': continue
                eq = eq and (getattr(self, attr) == getattr(other, attr))
            return eq
        else:
            return False
        
    
    # LEGACY, Old psp files use single halflife
    @classmethod
    def from_half_life(cls, halflife):
        return cls(fraction1=1,
                   halflife1=halflife)
        


class Wall(ModelItem):
    label = labels.WALLS

    _attr_dct = {
        "vertices": labels.VERTICES, 
        "shielding": labels.SHIELDING,
    }
    
    _attr_defaults = {
        labels.VERTICES: ZERO_VERTICES,
        labels.SHIELDING: labels.EMPTY_SHIELDING
    }
        
    def set_vertex(self, index, vertex):
        self.logger.debug('Test!!!!!!!')
        # needed by gui
        vertices = self.vertices.copy()
        vertices[index] = vertex
        self.vertices = vertices # generates event for gui if copied first
        

        
class CriticalPoint(ModelItem):
    default_name = 'Critical Point'
    label = labels.CRITICAL_POINTS

    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "occupancy_factor": labels.OCCUPANCY_FACTOR,
        'enabled': labels.ENABLED
    }
    
    _attr_defaults = {
        labels.NAME: default_name,
        labels.POSITION: ZERO_POSITION,
        labels.OCCUPANCY_FACTOR: 1,
        labels.ENABLED: True
    }

class SourceNM(ModelItem):
    default_name = 'Source NM'
    label = labels.SOURCES_NM
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION,  
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "isotope": labels.ISOTOPE,
        "self_shielding": labels.SELF_SHIELDING,
        "activity": labels.ACTIVITY,
        "duration": labels.DURATION,
        "apply_decay_correction": labels.APPLY_DECAY_CORRECTION,
        'biological_clearance': labels.BIOLOGICAL_CLEARANCE_MODEL,
        'enabled': labels.ENABLED
    }
    
    
    _attr_defaults = {
        labels.NAME: default_name,
        labels.POSITION: ZERO_POSITION,
        labels.NUMBER_OF_EXAMS: 1,
        labels.ISOTOPE: 'F-18',
        labels.SELF_SHIELDING: 'None', # must be str 'None' or 'Body' 
        labels.ACTIVITY: 1,
        labels.DURATION: 1,
        labels.APPLY_DECAY_CORRECTION: True,
        labels.BIOLOGICAL_CLEARANCE_MODEL: labels.EMPTY_BIOLOGICAL_CLEARANCE,
        labels.ENABLED: True}
                
        
    def _tiac_fraction(self, fraction=1, biological_halflife=None):
        if self.apply_decay_correction:
            half_life = CONSTANTS.get_isotope_by_name(self.isotope).half_life
            decay_constant = np.log(2) / half_life
        else:
            decay_constant = 0
        
        if biological_halflife:
            decay_constant += np.log(2) / biological_halflife
        
        if decay_constant > 0:
            tiac = fraction * self.activity / decay_constant * \
                (1 - np.exp(-decay_constant * self.duration))
        else:
            # no decay
            tiac = fraction * self.activity * self.duration
            
        return tiac
                
                
        
    @property
    def time_integrated_activity_coefficient_mbqh(self):
        
        
        # remainder will decay with physical decay 
        # remainder = 1 - fraction1 - fraction 2
        remainder = 1
        
        if self.apply_fraction1:
            remainder -= self.decay_fraction1
        if self.apply_fraction2:
             remainder -= self.decay_fraction2
    
        
        tiac = self._tiac_fraction(fraction=remainder)
        
        if self.apply_fraction1:
            tiac += self._tiac_fraction(self.decay_fraction1, 
                                        self.biological_halflife1)
        if self.apply_fraction2:
            tiac += self._tiac_fraction(self.decay_fraction2, 
                                        self.biological_halflife2)
        
        
        return tiac
    
    @property
    def tiac(self):
        return self.time_integrated_activity_coefficient_mbqh

class SourceXray(ModelItem):
    default_name = 'Source Xray'
    label = labels.SOURCES_XRAY
    _kvp = None
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "kvp": labels.KVP,
        "dap": labels.DAP,
        "enabled": labels.ENABLED,
    }
    
    _attr_defaults = {
        labels.NAME: default_name,
        labels.POSITION: ZERO_POSITION,
        labels.DAP: 1,
        labels.NUMBER_OF_EXAMS: 1,
        labels.ENABLED: True,
        labels.KVP: 120
        }

        

class SourceCT(ModelItem):
    default_name = 'Source CT'
    label = labels.SOURCES_CT
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "body_part": labels.CT_BODY_PART,
        "kvp": labels.KVP,
        "dlp": labels.DLP,
        'enabled': labels.ENABLED
    }
    
    
    _attr_defaults = {
        labels.NAME: default_name,
        labels.POSITION: ZERO_POSITION,
        labels.DLP: 1,
        labels.NUMBER_OF_EXAMS: 1,
        labels.CT_BODY_PART: 'Body',
        labels.KVP: 120,
        labels.ENABLED: True}
        
    
    @property
    def available_kvp(self):
        return list(set([item.kvp for item in CONSTANTS.ct]))
    
   
