import numpy as np
from pyrateshield.constants import CONSTANTS

def effective_decay_constant(physical_half_life=None, biological_half_life=None):
    
    effective_decay_constant = 0
    
    if physical_half_life is not None and physical_half_life > 0:
        effective_decay_constant += np.log(2) / physical_half_life
        
    if biological_half_life is not None and biological_half_life > 0:
        effective_decay_constant += np.log(2) / biological_half_life
        
    return effective_decay_constant


def remainder(clearance_model):
    # remaining fraction decays with physical_decay
    remainder = 1
    if clearance_model.apply_fraction1:
        remainder -= clearance_model.fraction1
    if clearance_model.apply_fraction2:
        remainder -= clearance_model.fraction2
    
    return remainder


def _tiac(decay_constant, activity, duration):
    if decay_constant is not None and decay_constant > 0:
        tiac = activity / decay_constant * (1 - np.exp(-decay_constant * duration))
    else:
        # no decay
        tiac = duration * activity
        
    return tiac
            
def tiac(source, clearance_model=None):
    return time_integrated_activity_coefficient_mbqh(source, 
                                                     clearance_model=clearance_model)


def time_integrated_activity_coefficient_mbqh(source, clearance_model=None):
    isotope = CONSTANTS.get_isotope_by_name(source.isotope)
    
    if source.apply_decay_correction:
        physical_half_life = isotope.half_life
    else:
        physical_half_life = None
    
    
    decay_constant = effective_decay_constant(physical_half_life)
    tiac = _tiac(decay_constant, source.activity, source.duration)
    
    if clearance_model is not None:
        tiac = remainder(clearance_model) * tiac
        
        if clearance_model.apply_fraction1:
            decay_constant = effective_decay_constant(
                physical_half_life=physical_half_life,
                                                      
                biological_half_life=clearance_model.half_life1)
            
            
            tiac += clearance_model.fraction1\
                * _tiac(decay_constant, source.activity, source.duration)
            
        if clearance_model.apply_fraction2:
            decay_constant = effective_decay_constant(
                physical_half_life=physical_half_life,
                biological_half_life=clearance_model.half_life2)
            
            
            tiac += clearance_model.fraction2\
                * _tiac(decay_constant, source.activity, source.duration)
        
    tiac *= source.number_of_exams
    
    return tiac
    