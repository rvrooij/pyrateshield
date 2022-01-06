from pyrateshield import labels, Logger, Observable

LOG_LEVEL = Logger.LEVEL_DEBUG



class ModelItem(Observable):
    EVENT_UPDATE = 'event_update'
    EVENT_ENABLED_CHANGED = 'event_enabled_changed'
    _attr_dct = {}
    _attr_defaults = {}
    _constants = None
    _enabled = True
    
    def __init__(self, enabled=True, **kwargs):
        Logger.__init__(self, log_level=LOG_LEVEL)
        Observable.__init__(self)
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
        

    @property
    def constants(self):
        if self._constants is None:
            self._constants = Constants()
        return self._constants
            
    def __copy__(self):
        return self.__class__.from_dict(self.to_dict())
            
    def __setattr__(self, attr_name, value):
        
        if attr_name == 'position':
            if value is not None:
                value = [value[0], value[1]] # force list!
                
        if attr_name == 'vertices' :# force list!
            if value is not None:
                value = [[value[0][0], value[0][1]],
                         [value[1][0], value[1][1]]]
                    
        if value is None:   
           if attr_name in self._attr_dct.keys():
               label = self._attr_dct[attr_name]
               if label in self._attr_defaults.keys():
                   value = self._attr_defaults[label]
                    
        super().__setattr__(attr_name, value)
            
        if attr_name in self._attr_dct.keys():
            self.emit(self.EVENT_UPDATE, event_data=self)
            
    def update_by_dict(self, dct):
        update = False
        for key, value in dct.items():
            attr = self.attr_from_label(key)
            if getattr(self, attr) != value:
                super().__setattr__(attr, value)
                update = True
        if update:
            self.emit(self.EVENT_UPDATE, self)
        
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
    
    
class NamedModelItem(ModelItem):
    EVENT_NAME_UPDATE = 'event_name_update'
    _name = None
    default_name = 'default_item_name'
    
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name

    @name.setter
    def name(self, name):
        if self._name != name:
            self._name = name
            self.emit(self.EVENT_NAME_UPDATE, self)
        return self
