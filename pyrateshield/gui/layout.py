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
    Materials: [models.CompositeMaterial] = []
    DoseMap: dict

    # Floorplan
    FloorplanFile: str #relative to folder
    origin: [0, 0]
    pixelsize: float
    Scale: float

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
        self.Isotopes = []
        self.CompositeMaterials = []
        self.BaseMaterials = []
        self.Scale = 0
        self.DoseMap = None
        
        self.project_directory = None

        self.import_constants(constantsfilename)

    def import_constants(self, fn):
        with open(fn) as file:
            document = yaml.safe_load(file)

        for YamlBaseMaterial in document["BaseMaterials"]:
            self.BaseMaterials.append( models.BaseMaterial(YamlBaseMaterial) )

        for YamlIsotope in document["Isotopes"]:
            self.Isotopes.append( models.Isotope(YamlIsotope) )

        print("Loading Constants succeeded")

    def add_material_density(self, base_material_list):
        for material in self.Materials:
            print(2)
            for YamlComponents in base_material_list:
                if YamlComponents["Name"] == material.MaterialType:
                    setattr(material, "Density", YamlComponents[material.DensityKey])

    def import_yaml(self, fn):
        with open(fn) as file:
            document = yaml.safe_load(file)        

        for YamlShielding in document["Shieldings"]:
            new_material = models.SingleMaterial(YamlShielding)
            self.Materials.append(new_material)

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

        floorplan_info = document["Floorplan"]
        self.FloorplanFile = None
        if floorplan_info["Filename"]:
            floorplan_path = os.path.join(os.path.dirname(fn), floorplan_info["Filename"])
            if os.path.exists(floorplan_path):
                self.FloorplanFile = floorplan_path
            else:
                print(f'Floor plan filename ({floorplan_info["Filename"]}) specified in {fn} does not exist...')

        self.origin = floorplan_info["Origin"]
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
            #cline = ContourLine(contourline[0], contourline[1], contourline[2], contourline[3])
            self.ContourLines.append(contourline)
        self.DisplayUnits = dosemap_info["Display units"]

        print("Loading Yaml succeeded")

    def export_yaml(self):
        ct_list = []
        nm_list = []
        xray_list = []
        barriers = []
        critical_points = []
        materials = []
        contourlines = []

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

        for material in self.Materials:
            materials.append(material.write_dict())
        for contour in self.ContourLines:
            countourarr = [contour.levels, contour.color, contour.linestyle, contour.linewidth]
            contourlines.append(countourarr)



        Yaml = {
            "Floorplan": {
               "Filename": self.FloorplanFile,
               "Origin": self.origin,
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
                "Contour lines": contourlines,
                "Display units": self.DisplayUnits
            },

            "Shieldings": materials,
            "Barriers": barriers,
            "Sources": {"CT": ct_list,
                        "NM": nm_list,
                        "Xray": xray_list},
            "Critical Points": critical_points
        }
        return Yaml

    def get_isotope(self, name):
        return next((x for x in Isotope if x.Name == name), None)

    def get_isotope_names(self):
        return [i.Name for i in self.Isotopes]


if __name__ == "__main__":
    filename = "examples/Project/layout.yml"
    constantfilename = "pyrateshield/constants.yml"
    results = "examples/AZU - simplified/results.yml"
    layout = Layout(constantfilename)
    layout.import_yaml(filename)
    print(yaml.dump(layout))
    with open(results, "w") as file:
        documents = yaml.dump(layout, file)
    for Isotope in layout.Isotopes:
        if Isotope.write_dict():
            print(Isotope.Name, "is Succesful!")

    print(layout.get_isotope_names())
