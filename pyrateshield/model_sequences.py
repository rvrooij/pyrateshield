# -*- coding: utf-8 -*-
"""
Created on Mon Feb 21 14:41:18 2022

@author: 757021
"""
from PyQt5.QtCore import pyqtSignal, QAbstractListModel, Qt, QModelIndex
from pyrateshield import model_items, labels
import numpy as np
import yaml


class ModelItemSequence(QAbstractListModel):
    nameChanged = pyqtSignal(str, str)
    
    default_item_name = None
    empty_item_name = None
    
    def __init__(self, *args, items=None,  **kwargs):
        QAbstractListModel.__init__(self, *args, **kwargs)
        
        items = items or []
        
        if self.empty_item_name is not None:
            names = [item.name for item in items]
            if self.empty_item_name not in names:
                items = [self.item_class(name=self.empty_item_name), *items]
       
        self.items = []
        for item in items:
            self.addItem(item)
    
    # Tricky stuff to make the object pickable
    def __getstate__(self):
        return {'items': [item.to_dict() for item in self.items]}
    
    def __setstate__(self, dct):        
        self.__dict__ = dct
        self.items = [self.item_class.from_dict(item) for item in self.items]
    # End tricky stuff
        
    def __getitem__(self, index):
        return self.items[index]
    
    def __len__(self):
        return len(self.items)
    
    def __str__(self):
        return yaml.dump(self.to_list())
    
    def __repr__(self):
        return self.__str__()
    
    
    def data(self, index, role):

        row = index.row()
        nrows = len(self)
        
        
        if row >= nrows:
            row = nrows - 1
            
        if role == Qt.DisplayRole:

            if row >= 0:
                item = self[row]
            else:
                item = None
                
            
            if hasattr(item, 'name'):
                return item.name
            elif item is not None:
                return row
            
    def deleteItem(self, item):
        if hasattr(item, 'name') and item.name == self.empty_item_name:
            return False
       
        index = self.items.index(item)
        index = self.createIndex(self.items.index(item), 0)
        
        if not index.isValid() or not (0 <= index.row() < len(self.items)):
            return False

        item = self.itemAtIndex(index)
      
        self.beginRemoveRows( self.createIndex(index.row(), 0), index.row(), index.row())

        del self.items[index.row()]
     
        self.endRemoveRows()
        
        

        return True
    
    def addItem(self, item):
    
        self.beginInsertRows(QModelIndex(), len(self.items), len(self.items))
        item = self.checkName(item)
        self.items.append(item)     
        item.setParent(self)
        item.update_event.connect(self.emitDataChanged)
        self.endInsertRows()
     
    
        
    def emitDataChanged(self, event_data):
      
        item, label, old_value, value = event_data
        if label == labels.NAME:
            self.nameChanged.emit(old_value, value)
        
        index = self.indexForItem(item)
        self.dataChanged.emit(index, index)
        
    def itemByName(self, name):
        if name not in self.itemNames():
            return None
        else:
            return self.items[self.itemNames().index(name)]
        
    def itemNames(self):
        return [item.name for item in self.items]
        
        
    def indexForItem(self, item):
        if item not in self.items:
            return None
        else:
            index = self.items.index(item)
            return self.createIndex(index, index)

    def rowCount(self, index):
        return len(self.items)
    
    def itemAtIndex(self, index):
        row = index if isinstance(index, int) else index.row()
        if len(self) == 0 or row >= len(self):
            return None
        if isinstance(index, int):
            return self.items[index]        
        elif isinstance(index, QModelIndex):
            return self.items[index.row()]
    
    def checkName(self, item):
        if hasattr(item, 'name'):
            names = [item.name for item in self.items]
            if item.name in names:
                item.name = self.get_new_name()
        return item
    
    def get_new_name(self):
        # Just add a counter to the defualt name for the new name. If new name 
        # already in self.names then the counter is increased until the
        # new name is not already in self.names
        new_name =  self.item_class.default_name + ' 1'
        i = 1
        while new_name in [item.name for item in self.items]:
            i += 1
            new_name = self.item_class.default_name + ' ' + str(i)
        return new_name  
    
    @classmethod
    def from_list(cls, items):
        return cls(items=[cls.item_class.from_dict(item) for item in items])
    
    
    def to_list(self):
        return [item.to_dict() for item in self.items]

class CriticalPoints(ModelItemSequence):
    item_class = model_items.CriticalPoint
    default_item_name = 'critical point'

class Walls(ModelItemSequence):
    item_class = model_items.Wall
    shieldingChanged = pyqtSignal(object)
    
    
    @staticmethod
    def lineseg_dists(p, a, b):
        """Cartesian distance from point to line segment
    
        Edited to support arguments as series, from:
        https://stackoverflow.com/a/54442561/11208892
    
        Args:
            - p: np.array of single point, shape (2,) or 2D array, shape (x, 2)
            - a: np.array of shape (x, 2)
            - b: np.array of shape (x, 2)
        """
        # normalized tangent vectors
        d_ba = b - a
        num = np.hypot(d_ba[:, 0], d_ba[:, 1]).reshape(-1, 1)
        d = np.divide(d_ba, num, where=num!=0)
    
        # signed parallel distance components
        # rowwise dot products of 2D vectors
        s = np.multiply(a - p, d).sum(axis=1)
        t = np.multiply(p - b, d).sum(axis=1)
    
        # clamped parallel distance
        h = np.maximum.reduce([s, t, np.zeros(len(s))])
    
        # perpendicular distance component
        # rowwise cross products of 2D vectors  
        d_pa = p - a
        c = d_pa[:, 0] * d[:, 1] - d_pa[:, 1] * d[:, 0]
        
        distance = np.hypot(h, c)
        
        # zero length line segments --> points
        points = a[num[:, 0]==0]
        dpoints = np.sqrt((points[:, 0] - p[0]) ** 2 + (points[:, 1] - p[1]) ** 2)
                
        distance[num[:, 0]==0] = dpoints
    
        return distance
    
    def get_closest_vertex(self, position, exclude_wall=None):

        wall, _ = self.get_closest_wall(position, exclude_wall=exclude_wall)
        vv = np.asarray(wall.vertices)
        p = position
        vd = np.sqrt((vv[:, 0] - p[0])**2 + (vv[:, 1] - p[1])**2)
        vi = np.where(vd==np.min(vd))[0][0]
        return wall, vi, np.min(vd)
    
    def get_closest_wall(self, position, exclude_wall):            
        walls = [wall for wall in self.items if wall is not exclude_wall]

        p = np.asarray(position, dtype=float)
        
        vertices = np.stack([wall.vertices for wall in walls])
        
        d = Walls.lineseg_dists(p, vertices[:, 0, :], vertices[:, 1, :])
        
        distance = np.min(d)
        index = np.where(d==distance)[0][0]
                
        return walls[index], distance
    
    def emitDataChanged(self, event_data):        
        super().emitDataChanged(event_data)
        item, label, old_value, value = event_data
        if label == labels.SHIELDING:                     
            self.shieldingChanged.emit(item)
            
            
class SourcesNM(ModelItemSequence):
    item_class = model_items.SourceNM


class SourcesXray(ModelItemSequence):
    item_class = model_items.SourceXray

class SourcesCT(ModelItemSequence):
    item_class = model_items.SourceCT
 
class Clearances(ModelItemSequence):
    item_class = model_items.Clearance
    
    empty_item_name = labels.EMPTY_CLEARANCE
    
    def items_in_use(self):
        item_names = [source.clearance for source in self.parent().sources_nm]
        items =  [self.itemByName(name) for name in item_names]
        return items
        
    
class Materials(ModelItemSequence):
    item_class = model_items.Material
    empty_item_name = labels.EMPTY_MATERIAL
    
    def items_in_use(self):
    
        item_names = []
        for shielding in self.parent().shieldings:
            item_names += [shielding.materials[0][0]]
            if len(shielding.materials) > 1:
                item_names += [shielding.materials[1][0]]
        item_names = list(set(item_names))
        items = [self.itemByName(name) for name in item_names]
        return items
    
    
   
    
class Shieldings(ModelItemSequence):
    item_class = model_items.Shielding
    styleChanged = pyqtSignal(object)
    empty_item_name = labels.EMPTY_SHIELDING

    def emitDataChanged(self, event_data):
        super().emitDataChanged(event_data)
        item, label, old_value, value = event_data
        if label in (labels.COLOR, labels.LINEWIDTH):                     
            self.styleChanged.emit(item)
            
    def items_in_use(self):    
        item_names = [wall.shielding for wall in self.parent().walls]
        items =  [self.itemByName(name) for name in item_names]
        return items
    
        