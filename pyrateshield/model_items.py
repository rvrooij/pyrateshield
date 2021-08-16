from pyrateshield import labels
from pyrateshield import labels
from collections.abc import Sequence
import imageio
import  numpy as np
import os
import yaml

CONSTANTS_FILE = "constants.yml"

### Base class
class ModelItem:
    _attr_dct = {}
    
    def __init__(self):
        for var in self._attr_dct.keys():
            setattr(self, var, None)
    
    @classmethod
    def from_dict(cls, dct):
        obj = cls()
        for var, label in obj._attr_dct.items():
            setattr(obj, var, dct[label])
        return obj
    
    def to_dict(self):
        return {label: getattr(self, var) for var, label in self._attr_dct.items()}
    
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])
    
    def __repr__(self):
        # handig voor debuggen en introspectie niet confrom python standaard
        return self.__str__()


class Isotopes(Sequence):

    def __init__(self, isotopes):
        self._isotopes = isotopes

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
       
    
    @classmethod
    def from_list(cls, lst):
        return cls([Isotope.from_dict(item) for item in lst])
    
    @classmethod
    def from_yaml(cls):
        try:
            wdir = os.path.split(__file__)[0]
        except:
            wdir = os.getcwd()
            
        filename = os.path.join(wdir, CONSTANTS_FILE)        
        
        with open(filename) as f:
            constants = yaml.safe_load(f)
        
        return cls.from_list(constants[labels.ISOTOPES])
    
    def __str__(self):
        return "\n".join([str(item) for item in self])


###

class Material(ModelItem):
    _attr_dct = {
        "name": labels.NAME,
    }
    
class Isotope(ModelItem):
    _attr_dct = {
        "name": labels.NAME,
        "half_life": labels.HALF_LIFE,
        "self_shielding_options": labels.SELF_SHIELDING_OPTIONS,
    }

class ArcherParams(ModelItem):
    _attr_dct = {
        "kvp": labels.KVP,
        "archer": labels.ARCHER,
        "dcc": labels.DCC,
    }


class Grid:
    # @ Rob pyshield roept overal grid.X en grid.Y aan waarbij X en Y met 
    # meshgrid gegenereerd zijn. Pyshield code is iets leesbaarder op deze 
    # manier. Zie ook get_grid bij floor plan
    
    def __init__(self, X, Y, extent=None):
        self.X = X
        self.Y = Y
        self.extent = extent
    

class Floorplan(ModelItem):
    _attr_dct = {
        "pixel_size_cm": labels.PIXEL_SIZE_CM,
        "origin_cm": labels.ORIGIN_CM,
        "filename": labels.FILENAME,
    }
    _filename = None
    _image = None    
    

    @property
    def image(self):
        if self._image is None:
            if self.filename is not None:
                self._image = imageio.imread(self.filename)
                print("Loaded image:", self.filename)
            else:
                msg = 'Handle empty floorplans somehow in the future'
                raise NotImplementedError(msg)
        return self._image
        
            
    @property
    def extent(self):
        # @Rob het is handig om extent dynamisch te bepalen omdat we de 
        # floorplan ook eenvoudig willen kunnen wijzigen. 
        return (-self.origin_cm[0],
                self.image.shape[1] * self.pixel_size_cm - self.origin_cm[0],
                -self.origin_cm[1],
                self.image.shape[0] * self.pixel_size_cm - self.origin_cm[1])

    def get_grid(self, grid_matrix_size):
        # @ Rob het zou handig zijn als pyshield en quikmap op dezelfde manier
        # het grid creeeren. Dit is de implementatie van pyshield. Check maar
        # even of dit ook werkt voor quikmap. Zo niet even samen kijken naar
        # de definities. 
        
        def get_spaced_axis(xi_range, gi):
            start, stop = xi_range
            start += 0.5 * gi
            stop += 0.5 * gi
            p = np.arange(start, stop, step=gi)
            return p
        
        yi_range = self.extent[1] - self.extent[0]

        grid_spacing = yi_range / grid_matrix_size

        xi = get_spaced_axis(self.extent[0:2], grid_spacing)

        # why is y inverted ?? (probably because y-axis increases from bottom
        # to top instead of standard top to bottom).
        yi = get_spaced_axis(self.extent[2:][::-1],  -1 * grid_spacing)

        X, Y = np.meshgrid(xi, yi)
        
        return Grid(X, Y, extent=self.extent)
        
    
    def write_to_disk(self):
        if self.filename is not None:
            imageio.imwrite(self.filename, self.image)
        else:
            raise IOError("No filename defined!")
    
    @property
    def filename(self):
        if os.path.dirname(self._filename) == '':
            # need this to use test_model_in in pyshield
            dirname = os.path.split(__file__)[0]
            filename = os.path.join(dirname, self._filename)
        else:
            filename = self._filename
            
            
        return filename

    @filename.setter
    def filename(self, filename):
        self._filename = filename
        self._image = None # image wordt automatisch opnieuw gelezen op deze manier
    
    
    
class Dosemap(ModelItem):
    _attr_dct = {
        "grid_matrix_size": labels.GRID_MATRIX_SIZE,
        "extent": labels.EXTENT,
    }
    
    def get_shape(self):
        x0, x1, y0, y1 = self.extent
        y_size = self.grid_matrix_size
        return (int(y_size * (y1-y0)/(x1-x0)), int(y_size))


    

class Shielding(ModelItem):
    _attr_dct = {
        "name": labels.NAME,
        "color": labels.COLOR,
        "linewidth": labels.LINEWIDTH,
        "materials": labels.MATERIALS,
    }

class Wall(ModelItem):       
    _attr_dct = {
        "vertices": labels.VERTICES, 
        "shielding": labels.SHIELDING,
    }

class CriticalPoint(ModelItem):
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "occupancy_factor": labels.OCCUPANCY_FACTOR,
    }

class SourceNM(ModelItem):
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
    def time_integrated_activity_coefficient_mbqh(self):
        # @ Rob ook deze is handig om gelijk te houden tussen pyshield en 
        # quickmap
        
        # definitie van time integrated activity coefficient is in MBq * h
        
        isotopes = Isotopes.from_yaml()
        
        isotope = isotopes[self.isotope]
        
        activity = self.activity * self.number_of_exams 
        
        if self.apply_decay_correction:
            decay_constant = np.log(2) / (isotope.half_life)
            
            if self.apply_biological_decay:
                decay_constant += np.log(2) / self.biological_halflife_hours
        
        
            tiac = activity / decay_constant * \
                (1 - np.exp(-decay_constant * self.duration))
        else:
            tiac = activity * self.duration
        return tiac
    
    @property
    def tiac_mbqh(self):
        return self.time_integrated_activity_coefficient_mbqh
        
 

class SourceXray(ModelItem):
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "kvp": labels.KVP,
        "dap": labels.DAP,
    }

class SourceCT(ModelItem):
    _attr_dct = {
        "name": labels.NAME,
        "position": labels.POSITION, 
        "number_of_exams": labels.NUMBER_OF_EXAMS,
        "body_part": labels.BODY_PART,
        "kvp": labels.KVP,
        "dlp": labels.DLP,
    }
