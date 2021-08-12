import models
import yaml

in_file = "test_model_in.yml"
out_file = "test_model_out.yml"

model_yaml = yaml.safe_load(open(in_file))

out_dict = {
    "shieldings": [],
    "sources_ct": [],
    "sources_nm": [],
    "sources_xray": [],
    "walls": [],
    }

shieldings = []
sources_nm = []
sources_ct = []
sources_xray = []
walls = []

print("\nShieldings")
for dct in model_yaml["shieldings"]:
    obj = models.Shielding.from_dict(dct)
    print(obj)
    shieldings.append(obj)    
    out_dict["shieldings"].append(obj.to_dict())

print("\nSources CT")
for dct in model_yaml["sources_ct"]:
    obj = models.SourceCT.from_dict(dct)    
    sources_ct.append(obj)
    print(obj)    
    out_dict["sources_ct"].append(obj.to_dict())

print("\nSources NM")
for dct in model_yaml["sources_nm"]:
    obj = models.SourceNM.from_dict(dct)    
    sources_nm.append(obj)
    print(obj)
    out_dict["sources_nm"].append(obj.to_dict())

print("\nSources Xray")
for dct in model_yaml["sources_xray"]:
    obj = models.SourceXray.from_dict(dct)    
    sources_xray.append(obj)
    print(obj)
    out_dict["sources_xray"].append(obj.to_dict())

print("\nWalls")
for dct in model_yaml["walls"]:
    obj = models.Wall.from_dict(dct)    
    walls.append(obj)
    print(obj)
    out_dict["walls"].append(obj.to_dict())


with open(out_file, "w") as f:
    yaml.dump(out_dict, f, default_flow_style=False)
