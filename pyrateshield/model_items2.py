
import os
import yaml

from pyrateshield import labels, Logger, Observable

from collections.abc import Sequence
import imageio
import numpy as np

CONSTANTS_FILE = "constants.yml"
LOG_LEVEL = Logger.LEVEL_DEBUG


def equal_position(position1, position2):
    return position1[0] == position2[0]\
        and position1[1] == position2[1]
        
def equal_vertices(vertices1, vertices2):
    return equal_position(vertices1[0], vertices2[0])\
        and equal_position(vertices1[1], vertices2[1])
        

def zero_vertices():
    return [[0, 0], [0, 0]]


        


# class Position(Observable, Sequence):
#     EVENT_X_UPDATE = 'event_x_update'
#     EVENT_Y_UPDATE = 'event_y_update'
#     def __init__(self, x=0, y=0):
#         Observable.__init__(self, log_level=LOG_LEVEL)
#         Sequence.__init__(self)
#         self.position = [x, y]
        
        
#     def __eq__(self, other):
#         if not isinstance(other, Position):
#             return False
#         else:
#             return (self.x == other.x) and (self.y == other.y)
    
#     def __len__(self):
#         return len(self.position)
    
#     def __getitem__(self, index):
#         return self.position[index]
    
#     def __str__(self):
#         return f'x: {self.x} cm, y: {self.y} cm'
    
#     def __repr__(self):
#         return self.__str__()
    
#     @property
#     def x(self):
#         return self[0]
    
#     @property
#     def y(self):
#         return self[1]
            
#     @x.setter
#     def x(self, value):
#         old_value = self.x
#         value = float(value)
        
#         update = False
#         if value != self[0]:
#             update = True
        
#         self.position[0] = value
        
#         if update:
#             self.emit(self.EVENT_X_UPDATE, (old_value, self.x))
            
#     @y.setter
#     def y(self, value):
#         old_value = self.y
#         value = float(value)
        
#         update = False
#         if value != self[1]:
#             update = True
        
#         self.position[1] = value
        
#         if update:
#             self.emit(self.EVENT_Y_UPDATE, (old_value, self[1]))
            
#     def update_by_list(self, list_data):
#         self.x = list_data[0]
#         self.y = list_data[1]
    
#     def to_list(self):
#         return [self.x, self.y]
    
#     @classmethod
#     def from_list(cls, list_data):
#         return cls(x=list_data[0], y=list_data[1])


# class Vertices(Sequence):
#     def __init__(self, positions=None):
#         if positions is None:
#             positions = [Position(), Position()]
#         self._positions = positions
        
#     def __str__(self):
#         value = ''
#         for item in self:
#             value += '\n\t ' + str(item) 
         
        
#         return value
    
#     def __repr__(self):
#         return self.__str__()
        
        
#     def __eq__(self, other):
#         if not isinstance(other, Vertices):
#             return False
#         else:
#             return all([si==oi for si, oi in zip(self, other)])
    
#     def __len__(self):
#         return len(self.positions)
    
#     def __getitem__(self, index):
#         return self._positions[index]
    
#     def update(self, index, position):
#         self[index].x = position.x
#         self[index].y = position.y
        
#     def update_all(self, positions):
#         for item, position in zip(self, positions):
#             item.x = position.x
#             item.y = position.y
    
#     @classmethod
#     def from_list(cls, list_data):
#         point1, point2 = list_data
#         if not isinstance(point1, Position):
#             point1 = Position.from_list(point1)
#         if not isinstance(point2, Position):
#             point2 = Position.from_list(point2)
            
#         return cls(positions=(point1, point2))

#     def to_list(self):
#         return [item.to_list() for item in self]         
    
 
class ModelItem(Observable):
    EVENT_UPDATE = 'event_update'
    _attr_dct = {'Enabled': 'enabled'}
    

    _constants = None
    
    def __init__(self, **kwargs):
        log_level = kwargs.pop('log_level', LOG_LEVEL)
        Observable.__init__(self, log_level=log_level)
        
        for key, value in kwargs.items():
            setattr(self, key, value)
            
    @property
    def constants(self):
        if self._constants is None:
            self._constants = Constants()
        return self._constants
            
    def __copy__(self):
        return self.__class__.from_dict(self.to_dict())
     
        
    def to_dict(self):
        dct = {label: getattr(self, var)\
               for var, label in self._attr_dct.items()}
        
        return dct
    
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])
    
    def __repr__(self):
        return self.__str__()
    
    def update_by_dict(self, dct):
        for var, label in self._attr_dct.items():
            if label in dct.keys():
                value = dct[label]
                setattr(self, var, value)
    
        return self
    
    
    @classmethod
    def from_dict(cls, dct):
        obj = cls()
        obj.update_by_dict(dct)
        return obj
    



class EnabledModelItem(ModelItem):
    default_enabled = True
    _enabled = None
    
    @property
    def enabled(self):
        if self._enabled is None:
            self._enabled = self.default_enabled
        return self._enabled

    @enabled.setter
    def enabled(self, value):
        old_value = self.enabled
        if self._enabled != value:
            self._enabled = value
            self.emit(self.EVENT_UPDATE, old_value, self._attr_dct['enabled'], self.enabled)
            
    
    def to_dict(self):
        dct = super().to_dict()
        dct[labels.ENABLED] = self.enabled
        return dct
    
    
    


class Shielding(ModelItem):
    
    label = labels.SHIELDINGS

    default_name = 'shielding'
    default_color = 'red'
    default_linewidth = 1
    
    _color = None
    _linewidth = None
    _name = None
    

    _materials = None

    _attr_dct = {
        "name": labels.NAME,
        "color": labels.COLOR,
        "linewidth": labels.LINEWIDTH,
        "materials": labels.MATERIALS,
    }
    
    _attr_defaults = {labels.COLOR: 'red',
                      labels.LINEWIDTH: 1,
                      labels.NAME: 'shielding'}
    

        
    def __eq__(self, other):
        if not isinstance(other, Shielding):
            return False
        
        if len(self.materials) != len(other.materials):
            return False
        
        is_eq = self.color == other.color and self.linewidth == other.linewidth
        
        if len(self.materials) > 0:
            is_eq = is_eq and self.materials[0][0] == other.materials[0][0]
            is_eq = is_eq and self.materials[0][1] == other.materials[0][1]
        if len(self.materials) == 2:
            is_eq = is_eq and self.materials[1][0] == other.materials[1][0]
            is_eq = is_eq and self.materials[1][1] == other.materials[1][1]
        return is_eq
    
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name

    @name.setter
    def name(self, value):
        old_value = self.name
        if self._name != value:
            self._name = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['name'], old_value, self.name))
    
    @property
    def color(self):
        if self._color is None:
            self._color = self.default_color
        return self._color
            
    @color.setter
    def color(self, value):
        old_value = self.color
        if self._color != value:
            self._color = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['color'], old_value, self.color))
      
    @property
    def linewidth(self):
        if self._linewidth is None:
            self._linewidth = self.default_linewidth
        return self._linewidth
    
    @linewidth.setter
    def linewidth(self, value):
        old_value = self.linewidth
        if old_value != value:
            self._linewidth = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['linewidth'], old_value, self.linewidth))
        
    @property
    def materials(self):
        if self._materials is None:
            self._materials = [[labels.EMPTY_MATERIAL, 0], 
                               [labels.EMPTY_MATERIAL, 0]]
        return self._materials
    
    @materials.setter
    def materials(self, materials):
        self._materials = materials
        
    @property
    def available_materials(self):
        return list(set([item.name for item in self.constants.materials]))
    
        
        
class Material(ModelItem):
    label = labels.MATERIALS
    
    default_name = 'Lead'
    default_density = 11.35
    _density = None
    _name = None
    _attr_dct = {
        'name': labels.NAME,
        'density': labels.DENSITY}
    
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name
    
    @name.setter
    def name(self, value):
        old_value = self.name
        if self._name != value:
            self._name = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['name'], old_value, self.name))
        
    @property
    def density(self):
        if self._density is None:
            self._density = self.default_density
        return self._density

    @density.setter
    def density(self, value):
        old_value = self.density
        if self._density != value:
            self._density = value 
            self.emit(self.EVENT_UPDATE, (self._attr_dct['density'], old_value, self.density))
        return self
    

 

class Wall(ModelItem):
    label = labels.WALLS
    
    default_shielding = labels.EMPTY_SHIELDING

    _vertices = None
    _shielding = None
    
    _attr_dct = {
        "vertices": labels.VERTICES, 
        "shielding": labels.SHIELDING,
    }
    
    _attr_defaults = {
        labels.VERTICES: [[0, 0], [1, 1]],
        labels.SHIELDING: labels.EMPTY_SHIELDING
    }
    
        
    @property
    def vertices(self):
        if self._vertices is None:
            self._vertices = zero_vertices()
        return self._vertices

    @vertices.setter
    def vertices(self, value):
        if value is None:
            value = zero_vertices()

        old_value = self.vertices
        self.logger.debug(f'Setting vertices to: {str(value)}')
       
        if not equal_vertices(old_value, value):
            self._vertices = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['vertices'], old_value, self.vertices))
        return self
    
    @property
    def shielding(self):
        if self._shielding is None:
            self._shielding = self.default_shielding
        return self._shielding
    
    @shielding.setter
    def shielding(self, shielding):
        old_value = self.shielding
        if isinstance(shielding, Shielding):
           shielding = shielding.name
        if shielding != self.shielding:
            self._shielding = shielding
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['shielding'], old_value, self.shielding))

        
    def set_vertex(self, index, vertex):
        # needed by gui
        if vertex is None:
            vertex = [0, 0]
        old_value = self.vertices
        if not equal_position(old_value[index], vertex):
            self.vertices[index] = vertex    
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['vertices'], old_value, self.vertices))

        
        
        


class CriticalPoint(EnabledModelItem):
    label = labels.CRITICAL_POINTS


    default_name = 'Critical Point'
    default_position = None
    default_occupancy_factor = 1
    
    
    _name = None
    _position = None
    _occupancy_factor = None
    
    
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "occupancy_factor": labels.OCCUPANCY_FACTOR,
    }
    
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name
    
    @name.setter
    def name(self, value):
        if self._name != value:
            self._name = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['name'], self.name))
        
    @property
    def position(self):
        if self._position is None:
            self._position = [0, 0]
        return self._position
 
    @position.setter
    def position(self, value):
        old_value = self.position
        if value is None:
            value = [0, 0]
        if not equal_position(self.position, value):
            self._position = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['position'], old_value, self.position))
        return self

    @property
    def occupancy_factor(self):
        if self._occupancy_factor is None:
            self._occupancy_factor = self.default_occupancy_factor
        return self._occupancy_factor
    
    @occupancy_factor.setter
    def occupancy_factor(self, value):
        old_value = self.occupancy_factor
        if self._occupancy_factor != value:
            self._occupancy_factor = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['occupancy_factor'], old_value, self.occupancy_factor))
        return self


class SourceNM(EnabledModelItem):
    default_name = 'Source NM'
    label = labels.SOURCES_NM
    

    default_number_of_exams = 1
    default_isotope = 'F-18'
    default_self_shielding = 'None'
    default_activity = 1
    default_duration = 1
    default_apply_decay_correction = True
    default_apply_biological_decay = False
    default_biological_halflife_hours = 0
    
    _name = None
    _position = None
    _number_of_exams = None
    _isotope = None
    _activity = None
    _duration = None
    _self_shielding = None
    _apply_decay_correction = None
    _apply_biological_decay = None
    _biological_halflife_hours = None
    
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
    }
    
    
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name

    @name.setter
    def name(self, value):
        if self._name != value:
            self._name = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['name'], self.name))
    
    @property
    def position(self):
        if self._position is None:
            self._position = [0, 0]
        return self._position
    
    @position.setter
    def position(self, value):
        old_value = self.position
        if value is None:
            value = [0, 0]
        if not equal_position(self.position, value):
            self._position = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['position'], old_value, self.position))
        
    @property
    def number_of_exams(self):
        if self._number_of_exams is None:
            self._number_of_exams = self.default_number_of_exams
        return self._number_of_exams
    
    @number_of_exams.setter
    def number_of_exams(self, value):
        old_value = self.number_of_exams
        if self._number_of_exams != value:
            self._number_of_exams = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['number_of_exams'], old_value, self.number_of_exams))
    
    @property
    def isotope(self):
        if self._isotope is None:
            self._isotope = self.default_isotope
        return self._isotope
    
    @isotope.setter
    def isotope(self, value):
        old_value = self.isotope
        if self._isotope != value:
            self._isotope = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['isotope'], old_value, self.isotope))
    
    @property
    def self_shielding(self):
        if self._self_shielding is None:
            self._self_shielding = self.default_self_shielding
        return self._self_shielding
    
    @self_shielding.setter
    def self_shielding(self, value):
        old_value = self.self_shielding
        if self._self_shielding != value:
            self._self_shielding = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['self_shielding'], old_value, self.self_shielding))
                      
    @property
    def activity(self):
        if self._activity is None:
            self._activity = self.default_activity
        return self._activity
            
    @activity.setter
    def activity(self, value):
        old_value = self.activity
        if self._activity != value:
            self._activity = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['activity'], old_value, self.activity))
            
            
    @property
    def duration(self):
        if self._duration is None:
            self._duration = self.default_duration
        return self._duration
            
    @duration.setter
    def duration(self, value):
        old_value = self.duration
        if self._duration != value:
            self._duration = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['duration'], old_value, self.duration))
            
    @property
    def apply_decay_correction(self):
        if self._apply_decay_correction is None:
            self._apply_decay_correction = self.default_apply_decay_correction
        return self._apply_decay_correction
            
    @apply_decay_correction.setter
    def apply_decay_correction(self, value):
        old_value = self.apply_decay_correction
        if self._apply_decay_correction != value:
            self._apply_decay_correction = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['apply_decay_correction'], old_value, self.apply_decay_correction))
            
    @property
    def apply_biological_decay(self):
        if self._apply_biological_decay is None:
            self._apply_biological_decay = self.default_apply_biological_decay
        return self._apply_biological_decay
            
    @apply_biological_decay.setter
    def apply_biological_decay(self, value):
        old_value = self.apply_biological_decay
        if self._apply_biological_decay != value:
            self._apply_biological_decay = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['apply_biological_decay'], old_value, self.apply_biological_decay))
    
    @property
    def biological_halflife_hours(self):
        if self._biological_halflife_hours is None:
            self._biological_halflife_hours = self.default_biological_halflife_hours
        return self._biological_halflife_hours
            
    @biological_halflife_hours.setter
    def biological_halflife_hours(self, value):
        old_value = self.biological_halflife_hours
        if self._biological_halflife_hours != value:
            self._biological_halflife_hours = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['biological_halflife_hours'], old_value, self.biological_halflife_hours))
    
    
        
    @property
    def available_isotopes(self):
        return self.constants.isotopes.isotope_names
        
    @property
    def isotope(self):
        if self._isotope is None:
            self._isotope = self.constants.get_isotope_by_name(self.default_isotope)
        return self._isotope
    
    @isotope.setter
    def isotope(self, isotope):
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

class SourceXray(EnabledModelItem):
    label = labels.SOURCES_XRAY
    
    default_name = 'Source Xray'
    default_dap = 1
    default_number_of_exams = 1
    
    _name = None
    _kvp = None
    _position = None
    _number_of_exams = None
    _dap = None
    
    
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "kvp": labels.KVP,
        "dap": labels.DAP,
    } 
        
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name

    @name.setter
    def name(self, value):
        old_value = self.name
        if self._name != value:
            self._name = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['name'], old_value, self.name))

    @property
    def position(self):
        if self._position is None:
            self._position = [0, 0]
        return self._position
    
    @position.setter
    def position(self, value):
        old_value = self.position
        if value is None:
            value = [0, 0]
        if not equal_position(self.position, value):
            self._position = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['position'], old_value, self.position))
            
    @property
    def number_of_exams(self):
        if self._number_of_exams is None:
            self._number_of_exams = self.default_number_of_exams
        return self._number_of_exams
    
    @number_of_exams.setter
    def number_of_exams(self, value):
        old_value = self.number_of_exams
        if self._number_of_exams != value:
            self._number_of_exams = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['number_of_exams'], old_value, self.number_of_exams))

    @property
    def dap(self):
        if self._dap is None:
            self._dap = self.default_dap
        return self._dap
    
    @dap.setter
    def dap(self, value):
        old_value = self.dap
        if self._dap != value:
            self._dap = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['dap'], old_value, self.dap))
    
        
    @property 
    def kvp(self):
        if self._kvp is None:
            self._kvp = self.available_kvp[0]
        return self._kvp
    
    @kvp.setter
    def kvp(self, value):
        old_value = self.kvp
        if self._kvp != value:    
            self._kvp = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['kvp'], old_value, self.kvp))
            
    @property
    def available_kvp(self):
        return list(set([item.kvp for item in self.constants.xray]))
    
        



class SourceCT(EnabledModelItem):
    label = labels.SOURCES_CT
    
    default_name = 'Source CT'
    default_dlp = 1
    default_number_of_exams = 1
    default_body_part = 'Body'
    
    _name = None
    _kvp = None
    _position = None
    _number_of_exams = None
    _dlp = None
    _body_part = None
    
    

    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "body_part": labels.BODY_PART,
        "kvp": labels.KVP,
        "dlp": labels.DLP,
    }
    
    
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name

    @name.setter
    def name(self, value):
        if self._name != value:
            self._name = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['name'], self.name))
    
    @property
    def position(self):
        if self._position is None:
            self._position = [0, 0]
        return self._position
    
    @position.setter
    def position(self, value):
        old_value = self.position
        if value is None:
            value = [0, 0]
        if not equal_position(self.position, value):
            self._position = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['position'], old_value, self.position))
            
    @property
    def number_of_exams(self):
        if self._number_of_exams is None:
            self._number_of_exams = self.default_number_of_exams
        return self._number_of_exams
    
    @number_of_exams.setter
    def number_of_exams(self, value):
        old_value = self.number_of_exams
        if self._number_of_exams != value:
            self._number_of_exams = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['number_of_exams'], old_value, self.number_of_exams))

    @property
    def dlp(self):
        if self._dlp is None:
            self._dlp = self.default_dlp
        return self._dlp
    
    @dlp.setter
    def dlp(self, value):
        if self._dlp != value:
            self._dlp = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['dlp'], self.dlp))
            
    @property
    def body_part(self):
        if self._body_part is None:
            self._body_part = self.default_body_part
        return self._body_part
    
    @body_part.setter
    def body_part(self, value):
        if self._body_part != value:
            self._body_part = value 
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['body_part'], self.body_part))
             
        
    @property 
    def kvp(self):
        if self._kvp is None:
            self._kvp = self.available_kvp[0]
        return self._kvp
    
    @kvp.setter
    def kvp(self, value):
        old_value = self.kvp
        if self._kvp != value:    
            self._kvp = value
            self.emit(self.EVENT_UPDATE, 
                      (self._attr_dct['kvp'], old_value, self.kvp))
            
    @property
    def available_kvp(self):
        return list(set([item.kvp for item in self.constants.ct]))
    



class Isotopes(Sequence):
    def __init__(self, isotopes):
        self._isotopes = isotopes
    
    @property
    def isotope_names(self):
        return [item.name for item in self]

    def __len__(self):
        return len(self._isotopes)
    
    def __getitem__(self, idx):
        if isinstance(idx, str):
            items = [item for item in self if item.name==idx]
            if len(items) > 1 or len(items) == 0:
                raise IndexError(idx)
            else:
                return self[self.index(items[0])]     
            
        return self._isotopes[idx]
    

       
class Grid:
    _distance_map = None
    def __init__(self, X, Y):
        self.X = X
        self.Y = Y
        
    def distance_map_meters(self, x=0, y=0):
        x, y = (float(x), float(y))

        if self._distance_map is None:
            # cache results in dict when re-used
            self._distance_map = {}

        if (x, y) not in self._distance_map.keys():
            # no distance map yet calculated for point x, y
            distance_map = np.sqrt( ((self.X-x)/100)**2\
                                   + ((self.Y - y) / 100)**2)
            # add distance map for x, y to cache
            self._distance_map[(x, y)] = distance_map

        # return distance map
        return self._distance_map[(x, y)]
    
    @classmethod
    def make_grid(cls, shape=None, extent=None, grid_matrix_size=None):
        x0, x1, y0, y1 = extent
        xcoords = x0 + (np.arange(shape[1])+0.5)*(x1-x0)/shape[1]
        ycoords = y1 - (np.arange(shape[0])+0.5)*(y1-y0)/shape[0]
        return cls(*np.meshgrid(xcoords, ycoords, sparse=False))
    
    @staticmethod
    def multiply(*args):
        # used to multiple an iterable of arrays. Can be used safely if
        # iterable has just one element
        if len(args) == 1:
            return args[0]
        else:
            return np.prod(args, axis=0)
        
    @staticmethod
    def make_grid_pyshield(extent=None, grid_matrix_size=None):
        # Ga ik niet meer gebruiken maar laat er nog even in staan. Als ik
        # weer tegen rare problemen aanloop kan ik het nog gebruiken
        
        # onderstaant geeft 1 op 1 hetzelfde grid nu
        
        raise DeprecationWarning()
        def get_spaced_axis(xi_range, gi):
            start, stop = xi_range
            remainder = (stop - start) % grid_matrix_size
            offset = remainder / 2
            offset = 0
            start += 0.5 * gi
            p = np.arange(start+offset, stop, step=gi)
            return p
        
        yi_range = extent[3] - extent[2]
        xi_range = extent[1] - extent[0]
        
        grid_spacing_y = yi_range / grid_matrix_size
        
        
        grid_spacing_x = xi_range / (int(xi_range / grid_spacing_y))

        xi = get_spaced_axis(extent[0:2], grid_spacing_x)

        # why is y inverted ?? (probably because y-axis increases from bottom
        # to top instead of standard top to bottom).
        yi = get_spaced_axis(extent[2:],  grid_spacing_y)[::-1]

        X, Y = np.meshgrid(xi, yi)
        
        return Grid(X, Y)
    



    
    
class Isotope(ModelItem):
    label = labels.ISOTOPE
    
    default_name = 'No Isotope'
    default_half_life = 0
    default_self_shielding_options = ['Body', 'None']
    
    _half_life = None
    _self_shielding_options = None
    _name = None
   
    _attr_dct = {
        'name': labels.NAME,
        'half_life': labels.HALF_LIFE,
        "self_shielding_options": labels.SELF_SHIELDING_OPTIONS,
        
    }
    
    _name = None
    
    
    @property
    def name(self):
        if self._name is None:
            self._name = self.default_name
        return self._name

    @name.setter
    def name(self, value):
        old_value = self.name
        if self._name != value:
            self._name = value
            self.emit(self.EVENT_UPDATE, (self._attr_dct['name'], old_value, self.name))
            
    @property
    def half_life(self):
        if self._half_life is None:
            self._half_life = self.default_half_life
        return self._half_life
            
    @half_life.setter
    def half_life(self, value):
        self._half_life = value
        
        
    @property
    def self_shielding_options(self):
        if self._self_shielding_options is None:
            self._self_shielding_options = self.default_self_shielding_options
        return self._self_shielding_options
        
    @self_shielding_options.setter
    def self_shielding_options(self, value):
        self._self_shielding_options = value

    
            
                      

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

class Dosemap(ModelItem):
    _grid = None
    _extent = None
    _grid_matrix_size = None
    
    
    _attr_dct = {
       "grid_matrix_size": labels.GRID_MATRIX_SIZE,
       "extent": labels.EXTENT,
       "engine": labels.ENGINE,
    }
    
    _attr_defaults = {labels.GRID_MATRIX_SIZE: 100,
                      labels.EXTENT: None,
                      labels.ENGINE: labels.RADTRACER} 
    
    @classmethod
    def from_dict(cls, dct):
        # HACK to be compatible with old files for now
        # engine is defined in dosemap and in Modlel ! FIX 
        dct[labels.ENGINE] = dct.pop(labels.ENGINE, labels.PYSHIELD)
        return super().from_dict(dct)
                  
    def to_grid_coords(self, coords_cm):
        shape = self.shape
        x, y = coords_cm
        x0, x1, y0, y1 = self.extent
        j = (y1-y)/(y1-y0) * shape[0] - 0.5
        i = (x-x0)/(x1-x0) * shape[1] - 0.5
        return np.array((j, i))
        
    @property
    def extent(self):
        if self._extent is None:
            self._extent = [0 , self.grid_matrix_size, 0, self.grid_matrix_size]        
        return self._extent
    
    @extent.setter
    def extent(self, extent):
        self._extent = [float(ei) for ei in extent] if extent else None
        self._grid = None
        self._shape = None
        
    @property
    def grid_matrix_size(self):
        if self._grid_matrix_size is None:
            self._grid_matrix_size = self._attr_defaults["grid_matrix_size"]
        return self._grid_matrix_size
    
    @grid_matrix_size.setter
    def grid_matrix_size(self, grid_matrix_size):
        self._grid_matrix_size = grid_matrix_size
        self._shape = None
        self._grid = None
        
    @property
    def grid(self):  
        if self._grid is None:
            grid = Grid.make_grid(shape=self.shape, 
                                  extent=self.extent,
                                  grid_matrix_size=self.grid_matrix_size)
            self._grid = grid
        return self._grid
    
    @property
    def shape(self):
        if self._shape is None:
            x0, x1, y0, y1 = self.extent
            y_size = self.grid_matrix_size
            self._shape = (int(y_size), int(y_size * (x1-x0)/(y1-y0)))
        return self._shape
    
class Geometry(ModelItem):
    _origin_cm = None
    _pixel_size_cm = None
    _attr_dct = {
        "pixel_size_cm":     labels.PIXEL_SIZE_CM,
        "origin_cm":         labels.ORIGIN_CM,
        'locked':            labels.LOCKED}
    
    _attr_defaults = {
        labels.PIXEL_SIZE_CM: 1,
        labels.ORIGIN_CM: [0, 0],
        labels.LOCKED: False}

    
    def get_extent(self, image):
        if image is None or self.pixel_size_cm is None\
            or self.origin_cm is None:
                return (0, 1, 0, 1)
        else:
            extent = (-self.origin_cm[0],
                      image.shape[1] * self.pixel_size_cm - self.origin_cm[0],
                      -self.origin_cm[1],
                      image.shape[0] * self.pixel_size_cm - self.origin_cm[1])
        return extent
    
    def pixels_to_cm(self, point):
        oo = self.origin_cm
        pp = self.pixel_size_cm
        return [point[0] * pp - oo[0], point[1] * pp - oo[1]]

    def cm_to_pixels(self, point):
        oo = self.origin_cm
        pp = self.pixel_size_cm
        return [(point[0] + oo[0])/ pp, (point[1] + oo[1]) / pp]
        


class MeasuredGeometry(Geometry):
    _distance_cm = None
    
    _attr_dct = {
        "origin_cm":         labels.ORIGIN_CM,
        "vertices_pixels":   labels.VERTICES_PIXELS,
        "distance_cm":       labels.REAL_WORLD_DISTANCE_CM,
        'locked':            False}
    
    _attr_defaults = {
        labels.REAL_WORLD_DISTANCE_CM: 1,
        labels.ORIGIN_CM: [0, 0],
        labels.VERTICES_PIXELS: [[0, 0], [1, 0]]}
    

    
    @property
    def vertices_cm(self):
        vv = self.vertices_pixels
        return [self.pixels_to_cm(vv[0]), self.pixels_to_cm(vv[1])]
    

    
    @property
    def distance_pixels(self):
        vvp = self.vertices_pixels
        dpixels = np.sqrt((vvp[0][0]-vvp[1][0])**2\
                          + (vvp[0][1] - vvp[1][1])**2)

        dpixels =  float(dpixels) if dpixels > 0 else 1
        return dpixels
    
    @property
    def pixel_size_cm(self):
        return self.distance_cm / self.distance_pixels
    
    def to_fixed_geometry(self):
        return Geometry(pixel_size_cm=self.pixel_size_cm,
                        origin_cm=self.origin_cm)
        
        
    
class Floorplan(ModelItem):
    EVENT_UPDATE_IMAGE     = 'event_update_image'
    EVENT_UPDATE_GEOMETRY  = 'event_geometry_update'
   
    _attr_dct = {
        "geometry": labels.GEOMETRY}
        
    _image = None    

    def __init__(self, *args, **kwargs):
        ModelItem.__init__(self, *args, **kwargs)
        

    @property
    def extent(self):
        return self.geometry.get_extent(self.image)

    @property
    def geometry(self):
        if self._geometry is None:
            self._geometry = Geometry()
        return self._geometry
    
    @geometry.setter
    def geometry(self, geometry):
        self._geometry = geometry
        self._connect_geometry()
        self.emit(self.EVENT_UPDATE_GEOMETRY, self.geometry)
        
    def _connect_geometry(self):
        callback = lambda _: self.emit(self.EVENT_UPDATE_GEOMETRY, 
                                       self.geometry)
        
        self.geometry.connect(self, self.geometry.EVENT_UPDATE, callback)
        
    def get_empty_image(self):
        return np.ones((100, 100, 3))
    
    @property
    def image(self):
        if self._image is None:
            self._image = self.get_empty_image()
        return self._image
    
    @image.setter
    def image(self, image):
        if image is self._image: return
        
        if not isinstance(image, np.ndarray):
            raise TypeError()
            
        if image.ndim == 2 and image.shape[0] > 1 and image.shape[1] > 1:
            image = np.stack([image]*3, axis=2) # convert to RGB
            
        if image.ndim == 3 and image.shape[0] > 1\
            and image.shape[1] > 1 and image.shape[2] in (3, 4):
            self._image = image
        else:
            raise ValueError('Type or shape of image is invalid!')
            
        self.emit(self.EVENT_UPDATE_IMAGE, self.image)
    
    def save_image_to_file(self, filename):
        imageio.imwrite(filename, self.image, format=".png")
    
    def load_image_from_file(self, file):
        self.image = imageio.imread(file)
        self.geometry.locked = False

    @classmethod
    def from_dict(cls, dct):
        obj = cls()
        for var, label in obj._attr_dct.items():
            value = dct[label]
            if label == labels.GEOMETRY:
                if labels.REAL_WORLD_DISTANCE_CM in value.keys():
                    value = MeasuredGeometry.from_dict(value)
                else:
                    value = Geometry.from_dict(value)
            setattr(obj, var, value)
        return obj
    
    def to_dict(self):
        dct = {label: getattr(self, var)\
               for var, label in self._attr_dct.items()}
        dct[labels.GEOMETRY] = dct[labels.GEOMETRY].to_dict()
        return dct
    

    
       

    
           
class Constants:
    def __init__(self):
        try:
            wdir = os.path.split(__file__)[0] 
        except:
            wdir = os.getcwd()
            
        with open(os.path.join(wdir, CONSTANTS_FILE)) as f:
            constants = yaml.safe_load(f)

        self.materials = [Material.from_dict(item)\
                          for item in constants[labels.MATERIALS]]
            
        self.isotopes = Isotopes([Isotope.from_dict(item)\
                         for item in constants[labels.ISOTOPES]])
            
        self.ct = [ArcherParamsCT.from_dict(item)\
                   for item in constants[labels.CT_PARAMETERS]]
            
        self.xray = [ArcherParamsXray.from_dict(item)\
                     for item in constants[labels.XRAY_PARAMETERS]]
        
        # Voor nu neem ik aan dat de self shielding options niet per isotoop 
        # verschillen. Eventueel later als feature toevoegen?
        self.self_shielding_options = constants[labels.SELF_SHIELDING_OPTIONS]
        
        self.body_part_options = constants[labels.BODY_PART_OPTIONS]

    def get_isotope_by_name(self, name):
        return [x for x in self.isotopes if x.name == name][0]
    
    def get_material_by_name(self, name):
        return [x for x in self.materials if x.name == name][0]
    

