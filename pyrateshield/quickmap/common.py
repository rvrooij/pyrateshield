import numpy as np
from abc import ABC, abstractmethod



class Isotope: #TODO read external isotope datafile
    def __init__(self, name):
        self.name = name
        self.h_10 = 1



class Source(ABC)
    def __init__(self, name, position):
        self.name = name
        position = np.array(position)
        if position.shape == (2,):
            self.position = np.array(position)
        else:
            raise ValueError("Invalid value for position {}. Required shape (2,) -> (x, y)".format(position))
    
    @abstractmethod
    def get_dose(self):
        pass
    

class SourceIsotope(Source):
    def __init__(self, name, position, isotope_name, activity, duration, number, apply_decay_correcton):
        super().__init__(name, position)
        
        self.isotope = Isotope(isotope_name)
        
        self.activity = float(activity)
        self.duration = float(duration)
        self.number = float(number)
        self.apply_decay_correcton = bool(apply_decay_correcton)
    
    def get_dose(self):
        return self.isotope.h_10 * self.activity * self.duration * self.number
        
class SourceXray(Source):
    pass
class SourceCT(Source):
    pass

class Material:
    name = None
    thickness = None

class Composite:
    name = None
    materials = []
    formatting = {
        "color": "black",
        "thickness": 2,
    }

class Barrier:
    vertices = None
    composite = None
    
    def __init__(self, vert=None, compound=None):
        if vert is not None:
            self.set_vertices(vert)
        if compound is not None:
            self.set_compound(compound)

    
    def set_compound(self, composite):
        if isinstance(composite, Composite):
            self.composite = composite
    
    def set_vertices(self, vertices):
        vertices = np.array(vertices)
        if vertices.shape == (2,2):
            self.vertices = vertices
        else:
            raise ValueError("Invalid value for vertices {}. Required shape (2,2) -> ((x1, y1), (x2, y2))".format(vertices))
