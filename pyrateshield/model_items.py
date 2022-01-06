import inspect

from pyrateshield import labels, Logger, Observable

import numpy as np


LOG_LEVEL = Logger.LEVEL_DEBUG



def equal_position(position1, position2):
    if  [position1, position2].count(None) == 1:
        return False
    elif [position1, position2].count(None) == 2:
        return True
    else:
        return position1[0] == position2[0]\
            and position1[1] == position2[1]
        
def equal_vertices(vertices1, vertices2):
    if  [vertices1, vertices2].count(None) == 1:
        return False
    elif [vertices1, vertices2].count(None) == 2:
        return True
    else:
        return equal_position(vertices1[0], vertices2[0])\
            and equal_position(vertices1[1], vertices2[1])

def equal_materials(materials1, materials2):
    if  [materials1, materials2].count(None) == 1:
        return False
    elif [materials1, materials2].count(None) == 2:
        return True
    elif len(materials1) != len(materials2):
            return False
    else:
        for key, value in materials1.items():
            if key not in materials2.keys():
                return False
            if materials2[key] != value:
                return False
        return True
                
    
def ZERO_VERTICES():
    return [[0, 0], [0, 0]]

def ZERO_POSITION():
   return [0, 0]      

def EMPTY_MATERIALS():
    # default for shielding
    return [[labels.EMPTY_MATERIAL, 0], 
            [labels.EMPTY_MATERIAL, 0]]
    
### Base class
class ModelItem(Observable):
    EVENT_UPDATE = 'event_update'
    _attr_dct = {}
    _attr_defaults = {}
    _constants = None
    _enabled = True
    
    def __init__(self, enabled=True, **kwargs):
        Observable.__init__(self, log_level=LOG_LEVEL)
        self.enabled = enabled
        for var in self._attr_dct.keys():
            if var in kwargs.keys():
                value = kwargs[var]
            else:
                value = None
            setattr(self, var, value)   

    @property
    def enabled(self):
        return self._enabled
    
    @enabled.setter
    def enabled(self, enabled):
        if self._enabled != enabled:
            self._enabled = enabled
            self.emit(self.EVENT_ENABLED_CHANGED, self)
        

    # @property
    # def constants(self):
    #     if self._constants is None:
    #         self._constants = Constants()
    #     return self._constants
            
    def __copy__(self):
        return self.__class__.from_dict(self.to_dict())
    
    def __getattr__(self, attr_name):
        # if value of attr name is None then search in _attr_defautls the
        # default value and return the default value
        # The values of attr_dict may contain functions or classes. 
        # A funcion will be called to get the value. For a class an instance will 
        # be created.
        if attr_name not in self.attr_dct.keys():
            return super().__getattr__(attr_name)
        
        
        # If attr already assigned get current value else None
        if hasattr(self, attr_name):
            value = super().__getattr__(attr_name)
        else:
            value = None
            
        # If value is None get default value
        if value is None:
            if attr_name in self._attr_defaults.keys():                                
                value = self._get_default_value(attr_name)
                setattr(self, attr_name, value)                
        return value
    
    def _get_default_value(self, attr_name):
        value = self._attr_defaults[attr_name]
        if inspect.isclass(value) or inspect.isfunction(value):
            value = value() # call or create instance
        
    def __setattr__(self, attr_name, value):
        if attr_name in self._attr_dct.keys():    
            old_value = getattr(self, attr_name)

        # Override None values to default values                
        if value is None and attr_name in self._attr_default.keys():
            value = self._get_default_value(attr_name)
        
        
        if attr_name == 'materials' and equal_materials(old_value, value):
                return # don't set and don't emit event
                
        elif attr_name == 'position':
            value = [value[0], value[1]] # force list!
            if equal_position(old_value, value):
                return # don't set and don't emit event
                
        elif attr_name == 'vertices' :# force list!            
            value = [[value[0][0], value[0][1]],
                     [value[1][0], value[1][1]]]
                
            if equal_vertices(old_value, value):
                return # don't set and don't emit event
        else:
            if old_value == value:
                return  # don't set and don't emit event
    
        super().__setattr__(attr_name, value)
            
        if attr_name in self._attr_dct.keys():
            # gather event_data and emit event
            value = getattr(self, attr_name)
            label = self._attr_dct[attr_name]
            event_data = label, old_value, value
            self.emit(self.EVENT_UPDATE, event_data=event_data)
            
    def update_by_dict(self, dct):
        changed_attributes = {}
        for key, value in dct.items():
            attr = self.attr_from_label(key)
            if getattr(self, attr) != value:
                super().__setattr__(attr, value)
                changed_attributes[key] = value
        if changed_attributes:
            self.emit(self.EVENT_UPDATE, changed_attributes)
            self.logger.debug(changed_attributes)
        
    @classmethod
    def from_dict(cls, dct):
        obj = cls()
        
        setattr(obj, 'enabled', dct.pop(labels.ENABLED, True))
        
        for var, label in obj._attr_dct.items():
            value = dct[label]
            setattr(obj, var, value)
        return obj

    def to_dict(self):
        dct = {label: getattr(self, var)\
               for var, label in self._attr_dct.items()}
        dct[labels.ENABLED] = self.enabled
        return dct
    
    def attr_from_label(self, label):
        if label == labels.ENABLED:
            return 'enabled'
        else:
            index = list(self._attr_dct.values()).index(label)
        return list(self._attr_dct.keys())[index]
        
    
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])
    
    def __repr__(self):
        return self.__str__()
    

class Material(ModelItem):
    default_name = 'Lead'
    default_density = 11.35
    
    _attr_dct = {
        'enabled': labels.ENABLED,
        'name': labels.NAME,
        'density': labels.DENSITY,
    }
    
    _attr_defaults = {labels.name: default_name,
                      labels.DENSITY: default_density,
                      labels.ENABLED: True}
    
    
class Isotope(ModelItem):
    default_name = 'F-18'
    
   
    _attr_dct = {
        "name": labels.NAME,
        "half_life": labels.HALF_LIFE,
        "self_shielding_options": labels.SELF_SHIELDING_OPTIONS,
        
    }
    
    _attr_defaults = {labels.NAME: default_name,
                      labels.HALF_LIFE: 1.8295,
                      labels.SELF_SHIELDING_OPTIONS: ['Body', 'None']}
                      

class ArcherParamsCT(ModelItem):
    _attr_dct = {
        "kvp": labels.KVP,
        "archer": labels.ARCHER,
        "scatter_fraction_body": labels.CT_SCATTER_FRACTION_BODY,
        "scatter_fraction_head": labels.CT_SCATTER_FRACTION_HEAD,
    }
class ArcherParamsXray(ModelItem):
    _attr_dct = {
        "kvp": labels.KVP,
        "archer": labels.ARCHER,
        "scatter_fraction": labels.XRAY_SCATTER_FRACTION,
    }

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
        return list(set([item.name for item in self.constants.materials]))
    
        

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
        vertices = self.vertices
        vertices[index] = vertex
        self.vertices = vertices # generates event for gui
        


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
        labels.SHIELDING: Shielding,
        labels.ACTIVITY: 1,
        labels.DURATION: 1,
        labels.APPLY_DECAY_CORRECTION: True,
        labels.APPLY_BIOLOGICAL_DECAY: False,
        labels.BIOLOGICAL_HALFLIFE: 0,
        labels.ENABLED: True}
        
    @property
    def available_isotopes(self):
        return self.constants.isotopes.isotope_names
        
    @property
    def isotope(self):
        return self._isotope
    
    @isotope.setter
    def isotope(self, isotope):
        # @Rob hier gelijk het isotope object toekennen vanuit de constants
        if isinstance(isotope, str):
            isotope = self.constants.get_isotope_by_name(isotope)
        self._isotope = isotope
        
    def to_dict(self):
        dct = super().to_dict()
        dct[labels.ISOTOPE] = self.isotope.name 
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
        labels.ENABLED: True
        } # KVP is a special case not included in default dict but coded below

        
    @property 
    def kvp(self):
        if self._kvp is None:
            self._kvp = self.available_kvp[0]
        return self._kvp
    
    
    @kvp.setter
    def kvp(self, value):
        old_value = self.kvp
        if old_value != value:
            self._kvp = value
            event_data = labels.KVP, old_value, self.kvp
            self.emit(self.EVENT_UPDATE, event_data=event_data)
            
    @property
    def available_kvp(self):
        return list(set([item.kvp for item in self.constants.xray]))
    
        



class SourceCT(ModelItem):
    default_name = 'Source CT'
    label = labels.SOURCES_CT
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "body_part": labels.BODY_PART,
        "kvp": labels.KVP,
        "dlp": labels.DLP,
        'enabled': labels.ENABLED
    }
    
    
    _attr_defaults = {
        labels.NAME: default_name,
        labels.POSITION: ZERO_POSITION,
        labels.DLP: 1,
        labels.NUMBER_OF_EXAMS: 1,
        labels.BODY_PART: 'Body',
        labels.ENABLED: True
        } # KVP is a special case not included in default dict but coded below

        
    @property 
    def kvp(self):
        if self._kvp is None:
            self._kvp = self.available_kvp[0]
        return self._kvp
    
    
    @kvp.setter
    def kvp(self, value):
        old_value = self.kvp
        if old_value != value:
            self._kvp = value
            event_data = labels.KVP, old_value, self.kvp
            self.emit(self.EVENT_UPDATE, event_data=event_data)
        
    @property
    def available_kvp(self):
        return list(set([item.kvp for item in self.constants.ct]))
    
           
    

