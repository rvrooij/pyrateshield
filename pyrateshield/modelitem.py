import inspect
from pyrateshield import labels, Logger, Observable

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
    

### Base class
class ModelItem(Observable):
    EVENT_UPDATE = 'event_update'
    _attr_dct = {}
    _attr_defaults = {}   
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
    
    

