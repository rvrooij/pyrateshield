from models import Wall, CriticalPoint, ISource, RadioactiveMaterial, CT, Xray, CompositeMaterial, Isotope
import yaml, os


class Layout:
    Walls: [Wall] = []
    Sources: [ISource] = []
    CriticalPoints: [CriticalPoint] = []
    Isotopes: [Isotope] = []
    Materials: [CompositeMaterial] = []
    Scale: float
    DoseMap: dict

    def importisotopes(self, fn):
        with open(fn) as file:
            document = yaml.full_load(file)
            print(document)

            for YamlIsotopes in document:
                isotope = Isotope()
                Name = YamlIsotopes.key

    def importyaml(self, fn):
        with open(fn) as file:
            document = yaml.full_load(file)
            print(document)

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
                location = [YamlNuclearSources.get('x (cm)'), YamlNuclearSources.get('y (cm)')]

                NM = RadioactiveMaterial(name, isotope, activity, duration, applydecaycorrection, quantity, location)
                self.Sources.append(NM)

            i = 0

            while i < len(self.Walls):
                print(self.Walls[i].Material, ' AND ', self.Walls[i].Vertices)
                i += 1
            """
            i=0
            while i < len():
                print(NuclearList[i].Name, ' ',NuclearList[i].Isotope, ' ',NuclearList[i].Activity, ' ', NuclearList[i].Duration)
                i += 1"""


if __name__ == "__main__":
    filename = "examples/AZU - simplified/layout.yml"
    layout = Layout()
    isotopefilename = "examples/AZU - simplified/isotopes.yml"
    """layout.importisotopes(isotopefilename)"""
    layout.importyaml(filename)
