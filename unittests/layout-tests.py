import os
import unittest

import yaml

from pyrateshield.gui.layout import Layout
from pyrateshield.gui.models import Isotope

filename = "projects/AZU - simplified/layout.yml"
constantfilename = "projects/AZU - simplified/constants.yml"
results = "projects/AZU - simplified/results.yml"

class TestExportFunction(unittest.TestCase):
    def test_Isotope_Dict(self):
        IsotopeDict= {
            "TestName": {
                "h(10) [uSv/h per MBq/m^2]": 0.0063,
                "labda [s^-1]": 1.2e-6,
                "Energy [keV]":[55.79,
                63,  # two peaks combined
                112.948,
                208.37,],
                "Abundance": [2.77E-2,
                0.91E-2,
                6.17e-2,
                10.36e-2]
                }
        }
        isotope = Isotope(IsotopeDict)
        self.assertEqual(IsotopeDict, isotope.write_dict())

    def test_Layout_Dict(self):
        filename = "layout.yml"
        constantfilename = "constants.yml"
        results = "results.yml"
        layout = Layout(constantfilename)
        layout.import_yaml(filename)

        with open(results, "w") as file:
            result = yaml.dump(layout.export_yaml(), file)

        layout2 = Layout(constantfilename)
        layout2.import_yaml(results)

        dict1 = layout.export_yaml()
        dict2 = layout2.export_yaml()
        self.maxDiff = None
        self.assertEqual(dict1, dict2)


if __name__ == '__main__':
    unittest.main()
