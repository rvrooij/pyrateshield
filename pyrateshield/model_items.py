import labels
import imageio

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



###

class Material(ModelItem):
    _attr_dct = {
        "name": labels.NAME,
        "density": labels.DENSITY,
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


class Floorplan(ModelItem):
    _attr_dct = {
        "pixelsize_cm": labels.PIXEL_SIZE_CM,
        "origin_cm": labels.ORIGIN_CM,
        "filename": labels.FILENAME,
    }
    _filename = None
    image = None    
    
    @property
    def filename(self):
        return self._filename

    @filename.setter
    def filename(self, filename):
        self._filename = filename
        
        if filename is not None:
            self.image = imageio.imread(filename)
            print("Loaded image:", filename)
        else:
            # allow empty floorplans
            self.image = None
    
    
    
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
