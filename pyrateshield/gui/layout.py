import os
import sys
import yaml
from pyrateshield.gui import models

'''
class ContourLine():
    def __init__(self, level, color, linestyle, linewidth):
        self.level = level
        self.color = color
        self.linestyle = linestyle
        self.linewidth = linewidth
'''


class Layout():
    Walls: [models.Wall] = []
    Sources: [models.ISource] = []
    CriticalPoints: [models.CriticalPoint] = []
    Isotopes: [models.Isotope] = []
    Materials: [models.Shielding] = []
    DoseMap: dict

    # Floorplan
    FloorplanFile: str  # relative to folder
    origin_cm: [0, 0]
    pixelsize: float
    Scale: float

    #PyShield
    grid: str #
    oblique: bool #Calculate angle through walls
    buildup: bool #Calculate radiation buildup behind walls

    # DoseMap
    SampleSpacing: float
    ColorBarTicks: float
    ColorMapAlpha: float
    ColorMapAlphaGradient: bool
    ColorMapAlphaLogScale: bool
    ColorMapMax: float
    ColorMapMin: float
    ColormapName: str
    ContourLines = []
    DisplayUnits: str

    def __init__(self, constantsfilename):
        self.Walls = []
        self.Sources = []
        self.CriticalPoints = []
        self.Isotopes = {}
        self.Shieldings = {}
        self.BaseMaterials = {}
        self.Scale = 0
        self.DoseMap = None
        self.ContourLines = []


        self.project_directory = None

        self.import_constants(constantsfilename)

    def import_constants(self, fn):
        print('FN!!!!', fn)
        with open(fn) as file:
            document = yaml.safe_load(file)

        for YamlBaseMaterial in document["BaseMaterials"]:
            new = models.BaseMaterial(YamlBaseMaterial)
            self.BaseMaterials[new.Name] = new

        for YamlIsotope in document["Isotopes"]:
            new = models.Isotope(YamlIsotope)
            self.Isotopes[new.Name] = new

        print("Loading Constants succeeded")

    def import_yaml(self, fn):
        with open(fn) as file:
            document = yaml.safe_load(file)

        for YamlShielding in document["Shieldings"]:
            new = models.Shielding(YamlShielding, self.BaseMaterials)
            self.Shieldings[new.Name] = new

        for YamlWall in document["Walls"]:
            new = models.Wall(YamlWall, self.Shieldings)
            self.Walls.append(new)

        for YamlSource in document["Sources"]["Nuclear"]:
            self.Sources.append(models.Nuclear(YamlSource, self.Isotopes))

        for YamlSource in document["Sources"]["CT"]:
            self.Sources.append(models.CT(YamlSource))

        for YamlSource in document["Sources"]["Xray"]:
            self.Sources.append(models.Xray(YamlSource))

        for YamlCriticalPoint in document["Critical Points"]:
            self.CriticalPoints.append(models.CriticalPoint(YamlCriticalPoint))

        floorplan_info = document["Floorplan"]
        self.FloorplanFile = None
        if floorplan_info["Filename"]:
            floorplan_path = os.path.join(os.path.dirname(fn), floorplan_info["Filename"])
            if os.path.exists(floorplan_path):
                self.FloorplanFile = floorplan_path
            else:
                print(f'Floor plan filename ({floorplan_info["Filename"]}) specified in {fn} does not exist...')

        self.origin_cm = floorplan_info["Origin"]
        self.pixelsize = floorplan_info["Pixelsize [cm]"]
        self.Scale = floorplan_info["Scale of drawing"]

        dosemap_info = document["Dosemap"]
        self.SampleSpacing = dosemap_info["Sample spacing [cm]"]
        self.ColorBarTicks = dosemap_info["Colorbar ticks"]
        self.ColorMapAlpha = dosemap_info["Colormap alpha"]
        self.ColorMapAlphaGradient = dosemap_info["Colormap alpha gradient"]
        self.ColorMapAlphaLogScale = dosemap_info["Colormap log scale"]
        self.ColorMapName = dosemap_info["Colormap name"]
        self.ColorMapMax = dosemap_info["Colormap max"]
        self.ColorMapMin = dosemap_info["Colormap min"]
        for contourline in dosemap_info["Contour lines"]:
            # cline = ContourLine(contourline[0], contourline[1], contourline[2], contourline[3])
            self.ContourLines.append(contourline)
        self.DisplayUnits = dosemap_info["Display units"]

        print("Loading Yaml succeeded")

    def export_yaml(self, filename=None):
        nm_list = [source.write_dict() for source in self.Sources if isinstance(source, models.Nuclear)]
        ct_list = [source.write_dict() for source in self.Sources if isinstance(source, models.CT)]
        xr_list = [source.write_dict() for source in self.Sources if isinstance(source, models.Xray)]

        walls = [wall.write_dict() for wall in self.Walls]

        critical_points = [critical_point.write_dict() for critical_point in self.CriticalPoints]

        shieldings = [shielding.write_dict() for shielding in self.Shieldings.values()]
        print(self.ContourLines)
        Yaml = {
            "Floorplan": {
               "Filename": os.path.basename(self.FloorplanFile),
               "Origin": self.origin_cm,
               "Pixelsize [cm]": self.pixelsize,
               "Scale of drawing": self.Scale
            },
            "Dosemap": {
                "Sample spacing [cm]": self.SampleSpacing,
                "Colorbar ticks": self.ColorBarTicks,
                "Colormap alpha": self.ColorMapAlpha,
                "Colormap alpha gradient": self.ColorMapAlphaGradient,
                "Colormap log scale": self.Scale,
                "Colormap max": self.ColorMapMax,
                "Colormap min": self.ColorMapMin,
                "Colormap name": self.ColorMapName,
                "Contour lines": self.ContourLines,
                "Display units": self.DisplayUnits
            },

            "Shieldings": shieldings,
            "Walls": walls,
            "Sources": {"CT": ct_list,
                        "Nuclear": nm_list,
                        "Xray": xr_list},
            "Critical Points": critical_points
        }

        if filename is not None:
            with open(filename, "w") as f:
                yaml.dump(Yaml, f)

        return Yaml

    def get_isotope(self, name):
        return next((x for x in Isotope if x.Name == name), None)

    def get_isotope_names(self):
        return self.Isotopes.keys()


if __name__ == "__main__":
    from pyrateshield import EXAMPLE_FOLDER, PYRATE_FOLDER
    filename = os.path.join(EXAMPLE_FOLDER, "Project/layout.yml")

    constantfilename = os.path.join(PYRATE_FOLDER, "constants.yml")
    results = os.path.join(EXAMPLE_FOLDER, "AZU - simplified/results.yml")
    layout = Layout(constantfilename)
    layout.import_yaml(filename)
    print(yaml.dump(layout))
    with open(results, "w") as file:
        documents = yaml.dump(layout, file)
    for Isotope in layout.Isotopes:
        if Isotope.write_dict():
            print(Isotope.Name, "is Succesful!")

    print(layout.get_isotope_names())
