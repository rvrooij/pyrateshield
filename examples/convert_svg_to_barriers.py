import os
from pyrateshield.quickmap import svg_to_barriers

this_folder = os.path.dirname(os.path.realpath(__file__))
svg = os.path.join(this_folder, "Project", "azu.svg")
svg_to_barriers.convert(svg, 0.01, bounds=[0,0,671,569])
