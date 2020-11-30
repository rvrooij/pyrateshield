import os
import sys
import yaml
from pyrateshield.gui.models import *


class Layout(dict):
    Walls: [Wall] = []
    Sources: [ISource] = []
    CriticalPoints: [CriticalPoint] = []
    Isotopes: [Isotope] = []
    Materials: [CompositeMaterial] = []
    Scale: float
    DoseMap: dict

    def __init__(self, layoutfilename, constantsfilename):
        self.Walls = []
        self.Sources = []
        self.CriticalPoints = []
        self.Isotopes = []
        self.Materials = []
        self.Scale = 0
        self.DoseMap = None
        self.import_constants(constantsfilename)
        self.import_yaml(layoutfilename)

    def import_constants(self, fn):
        with open(fn) as file:
            document = yaml.safe_load(file)
            for YamlMaterials in document["WallMaterials"]:
                new_material = SingleMaterial(YamlMaterials)
                self.Materials.append(new_material)

            self.add_material_density(document["BaseMaterials"])

            for YamlIsotopes in document["Isotopes"]:
                isotope = Isotope(YamlIsotopes)
                self.Isotopes.append(isotope)
        print("Loading Constants succeeded")

    def add_material_density(self, base_material_list):
        for material in self.Materials:
            for YamlComponents in base_material_list:
                if YamlComponents["Name"] == material.MaterialType:
                    setattr(material, "Density", YamlComponents[material.DensityKey])

    def import_yaml(self, fn):
        with open(fn) as file:
            document = yaml.safe_load(file)

            for YamlWalls in document["Barriers"]:
                wallMaterial = (material for material in self.Materials if material.Name == YamlWalls["Shielding"])
                wall = Wall(YamlWalls)
                self.Walls.append(wall)

            for YamlNuclearSources in document["Sources"]["NM"]:
                nm = RadioactiveMaterial(YamlNuclearSources)
                self.Sources.append(nm)

            for YamlCTSources in document["Sources"]["CT"]:
                ct_source = CT(YamlCTSources)
                self.Sources.append(ct_source)

            for YamlXraySources in document["Sources"]["Xray"]:

                xray_source = Xray(YamlXraySources)
                self.Sources.append(xray_source)

            for YamlCriticalPoints in document["Critical Points"]:
                critical_point = CriticalPoint(YamlCriticalPoints)
                self.CriticalPoints.append(critical_point)
        print("Loading Yaml succeeded")

    def export_yaml(self):
        ct_list = []
        nm_list = []
        xray_list = []
        barriers = []
        critical_points = []
        for source in self.Sources:
            if source.get_type() == "NM":
                nm_list.append(source.write_dict())
            if source.get_type() == "Xray":
                xray_list.append(source.write_dict())
            if source.get_type() == "CT":
                ct_list.append(source.write_dict())

        for wall in self.Walls:
            barriers.append(wall.write_dict())

        for critical_point in self.CriticalPoints:
            critical_points.append(critical_point.write_dict())

        Yaml = {
            "Barriers": barriers,
            "Sources": {"CT" : ct_list,
                       "NM" : nm_list,
                       "Xray" : xray_list},
            "Critical Points": critical_points
        }
        return Yaml

    def get_isotope(self, name):
        return next((x for x in Isotope if x.Name == name), None)

    def get_isotope_names(self):
        return [i.Name for i in self.Isotopes]




if __name__ == "__main__":
    filename = "examples/AZU - simplified/layout.yml"
    constantfilename = "examples/AZU - simplified/constants.yml"
    results = "examples/AZU - simplified/results.yml"
    layout = Layout(filename, constantfilename)
    print(yaml.dump(layout))
    with open(results, "w") as file:
        documents = yaml.dump(layout, file)
    for Isotope in layout.Isotopes:
        if Isotope.write_dict():
            print(Isotope.Name, "is Succesful!")

    print(layout.get_isotope_names())
