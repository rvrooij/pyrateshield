import argparse
from .dosemap import run
from .convert import convert

parser = argparse.ArgumentParser(description='Radtracer')
parser.add_argument("-c", "--convert", help="Convert previous style config file", action='store_true')
parser.add_argument("path", type=str, help="Folder containing floor plan and yaml files")
parser.add_argument("--svg", help="Convert previous style config file")
args = parser.parse_args()

def main():
    if args.convert:
        convert(args.path, args.svg)
    else:
        run(args.path)
        
