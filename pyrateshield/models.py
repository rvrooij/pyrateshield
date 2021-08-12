


class Shielding:
    def __init__(self, name, color, linewidth, materials):
        self.name = name
        self.color = color
        self.linewidth = linewidth
        self.materials = materials

    @classmethod
    def from_dict(cls, dct):
        return cls(**dct)

    def to_dict(self):
        return {
            "name": self.name,
            "color": self.color,
            "linewidth": self.linewidth,
            "materials": self.materials,
        }
        
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])


class Wall:       
    def __init__(self, vertices, shielding):
        self.vertices = vertices
        self.shielding = shielding

    @classmethod
    def from_dict(cls, dct):
        return cls(**dct)

    def to_dict(self):
        return {
            "vertices": self.vertices,
            "shielding": self.shielding,
        }
        
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])


class CriticalPoint:
    def __init__(self, name, position, occupancy_factor):
        self.name = name
        self.position = position
        self.occupancy_factor = occupancy_factor

    @classmethod
    def from_dict(cls, dct):
        return cls(**dct)

    def to_dict(self):
        return {
            "name": self.name,
            "position": self.position,
            "occupancy_factor": self.occupancy_factor,
        }
        
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])


class SourceNM:
    def __init__(self, name, position, number_of_exams, isotope, self_shielding, 
                       activity, duration, apply_decay_correction, 
                       apply_biological_decay, biological_halflife_hours):
        self.name = name
        self.position = position
        self.number_of_exams = number_of_exams
        self.isotope = isotope
        self.self_shielding = self_shielding
        self.activity = activity
        self.duration = duration
        self.apply_decay_correction = apply_decay_correction
        self.apply_biological_decay = apply_biological_decay
        self.biological_halflife_hours = biological_halflife_hours
        
    @classmethod
    def from_dict(cls, dct):
        return cls(**dct)

    def to_dict(self):
        return {
            "name": self.name,
            "position": self.position,
            "number_of_exams": self.number_of_exams,
            "isotope": self.isotope,
            "self_shielding": self.self_shielding,
            "activity": self.activity,
            "duration": self.duration,
            "apply_decay_correction": self.apply_decay_correction,
            "apply_biological_decay": self.apply_biological_decay,
            "biological_halflife_hours": self.biological_halflife_hours,
        }
    
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])


class SourceXray:
    def __init__(self, name, position, number_of_exams, kvp, dap):
        self.name = name
        self.position = position
        self.number_of_exams = number_of_exams
        self.kvp = kvp
        self.dap = dap

    @classmethod
    def from_dict(cls, dct):
        return cls(**dct)

    def to_dict(self):
        return {
            "name": self.name,
            "position": self.position,
            "number_of_exams": self.number_of_exams,
            "kvp": self.kvp,
            "dap": self.dlp,
        }
        
    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])


class SourceCT:
    def __init__(self, name, position, number_of_exams, body_part, kvp, dlp):
        self.name = name
        self.position = position
        self.number_of_exams = number_of_exams
        self.body_part = body_part
        self.kvp = kvp
        self.dlp = dlp

    @classmethod
    def from_dict(cls, dct):
        return cls(**dct)

    def to_dict(self):
        return {
            "name": self.name,
            "position": self.position,
            "number_of_exams": self.number_of_exams,
            "body_part": self.body_part,
            "kvp": self.kvp,
            "dlp": self.dlp,
        }

    def __str__(self):
        return "\n".join([f"{k}: {v}" for k, v in self.to_dict().items()])
