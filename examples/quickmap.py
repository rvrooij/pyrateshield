import os
from pyrateshield.quickmap import dosemap

this_folder = os.path.dirname(os.path.realpath(__file__))

dosemap.run(os.path.join(this_folder, "AZU_ext"))
#dosemap.run(os.path.join(this_folder, "PET-MRI"))
