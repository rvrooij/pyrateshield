import os
import sys
import yaml
from models import *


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
                name = YamlMaterials["Name"]
                density = 0
                material_type = YamlMaterials["Material"]
                thickness = YamlMaterials["Thickness [cm]"]
                for YamlComponents in document["BaseMaterials"]:
                    if YamlComponents["Name"] == material_type:
                        density = YamlComponents["Density [g/cm^3]"]
                new_material = SingleMaterial(name, thickness, density, material_type)
                self.Materials.append(new_material)

            for YamlIsotopes in document["Isotopes"]:
                name = YamlIsotopes
                YamlIsotope = document["Isotopes"][name]
                h10 = YamlIsotope.get("h(10) [uSv/h per MBq/m^2]", "No h10 given")
                labda = YamlIsotope.get("labda [s^-1]", "No Labda")
                energy = dict(zip(YamlIsotope.get("Energy [keV]", "No Energy given"), YamlIsotope.get("Abundance", "No Abundance Given")))
                isotope = Isotope(name, h10, labda, energy)
                self.Isotopes.append(isotope)
    print("Loading Constants succeeded")

    def import_yaml(self, fn):
        with open(fn) as file:
            document = yaml.safe_load(file)

            for YamlWalls in document["Barriers"]:
                wall = Wall(YamlWalls["Shielding"], YamlWalls["Vertices"])
                self.Walls.append(wall)

            for YamlNuclearSources in document["Sources"]["NM"]:
                name = YamlNuclearSources["Name"]
                isotope = YamlNuclearSources.get('Isotope')
                activity = YamlNuclearSources.get('Activity [MBq]')
                duration = YamlNuclearSources.get('Duration [h]')
                applydecaycorrection = YamlNuclearSources.get('Decay correction')
                quantity = YamlNuclearSources.get('Number of Exams')
                location = [YamlNuclearSources.get('x [cm]'), YamlNuclearSources.get('y [cm]')]

                NM = RadioactiveMaterial(name, isotope, activity, duration, applydecaycorrection, quantity, location)
                self.Sources.append(NM)

            for YamlCTSources in document["Sources"]["CT"]:
                name = YamlCTSources["Name"]
                bodypart = YamlCTSources["Body part"]
                DLP = YamlCTSources["DLP [Gycm]"]
                Quantity = YamlCTSources["Number of exams"]
                kVp = YamlCTSources["kVp"]
                location = [YamlCTSources["x [cm]"],YamlCTSources["y [cm]"]]

                CTSource = CT(name, DLP, kVp, bodypart, Quantity, location)
                self.Sources.append(CTSource)

            for YamlXraySources in document["Sources"]["Xray"]:
                name = YamlXraySources["Name"]
                DAP = YamlXraySources["DAP [Gycm2]"]
                Quantity = YamlXraySources["Number of exams"]
                kVp = YamlXraySources["kVp"]
                location = [YamlXraySources["x [cm]"],YamlXraySources["y [cm]"]]

                XraySource = Xray(name, DAP, kVp, Quantity, location)
                self.Sources.append(XraySource)

            for YamlCriticalPoints in document["Critical Points"]:
                criticalpoint = CriticalPoint(YamlCriticalPoints["Name"], YamlCriticalPoints["Occupancy Factor"], [YamlCriticalPoints["x [cm]"], YamlCriticalPoints["y [cm]"]])
                self.CriticalPoints.append(criticalpoint)
        print("Loading Yaml succeeded")



    def __repr__(self):
        return self.Walls + self.Materials + self.Isotopes + self.CriticalPoints + self.Sources


if __name__ == "__main__":
    filename = "examples/AZU - simplified/layout.yml"
    constantfilename = "examples/AZU - simplified/constants.yml"
    results = "examples/AZU - simplified/results.yml"
    layout = Layout(filename, constantfilename)
    print(yaml.dump(layout))
    with open(results, "w") as file:
        documents = yaml.dump(layout, file)
