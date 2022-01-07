
import inspect

from pyrateshield import labels, Logger, Observable

import numpy as np


from pyrateshield.modelitem import ModelItem
from pyrateshield.constants import Constants

import imageio
import numpy as np

CONSTANTS = Constants()


LOG_LEVEL = Logger.LEVEL_DEBUG


                
    
def ZERO_VERTICES():
    return [[0, 0], [0, 0]]

def ZERO_POSITION():
   return [0, 0]      

def EMPTY_MATERIALS():
    # default for shielding
    return [[labels.EMPTY_MATERIAL, 0], 
            [labels.EMPTY_MATERIAL, 0]]
    

    

# class Material(ModelItem):
#     default_name = 'Lead'
#     default_density = 11.35
    
#     _attr_dct = {
#         'enabled': labels.ENABLED,
#         'name': labels.NAME,
#         'density': labels.DENSITY,
#     }
    
#     _attr_defaults = {labels.NAME: default_name,
#                       labels.DENSITY: default_density,
#                       labels.ENABLED: True}
    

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
        "apply_biological_decay": labels.APPLY_BIOLOGICAL_DECAY,
        "biological_halflife_hours": labels.BIOLOGICAL_HALFLIFE,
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
        labels.APPLY_BIOLOGICAL_DECAY: False,
        labels.BIOLOGICAL_HALFLIFE: 0,
        labels.ENABLED: True}
        
    # @property
    # def available_isotopes(self):
    #     return self.constants.isotopes.isotope_names

        
    # @property
    # def isotope(self):
    #     return self._isotope
    
    # @isotope.setter
    # def isotope(self, isotope):
    #     self._isotope = CONSTANTS.get_isotope_by_name(isotope)
        
    def to_dict(self):
        dct = super().to_dict()
        #dct[labels.ISOTOPE] = self.isotope.name 
        return dct
        
    @property
    def time_integrated_activity_coefficient_mbqh(self):
        activity = self.activity * self.number_of_exams 
        
        if self.apply_decay_correction:
            decay_constant = np.log(2) / self.isotope.half_life
            
            if self.apply_biological_decay:
                decay_constant += np.log(2) / self.biological_halflife_hours
                
            tiac = activity / decay_constant * \
                (1 - np.exp(-decay_constant * self.duration))
        else:
            tiac = activity * self.duration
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
    
   
