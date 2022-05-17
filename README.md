# Pyrateshield 

Pyrateshield is a python application that performs radiation shielding 
calculations for nuclear medicine and radiology departments in hospitals.
The application has a user friendly graphical interface and no python coding 
or commandline intereactions are needed at all.

The application is intended to calculate the (necessaryradiation shielding in 
entire radiology and nuclear medicine departments. Nuclear Medicine sources, CT
sources and Xray sources can be defined and positioned on a floorplan in the GUI. 
Walls with a defined thickness and material can be drawn using the mouse.

The radiation dose rate can be visualized as heatmaps and (dose) isocontours 
on the floorplan. Critical points can be added to calculate the exact dose 
rate in specific points. Critical point results can be easily exported to Excel.

## Intended users 

(Medical) physicists and radiation protection officers who are working at a 
a nuclear medicine or radiology department in a hospital. 

## Installation & Starting Pyrateshield

### Windows

For windows standalone executables are distributed. To obatain a 
standalone executable look in the Windows folder of the dropbox link below:

[standalone windows executables](https://www.dropbox.com/sh/npu9e23rxlgsjm6/AADQDKJwMzWEmh75Dir3vQYGa?dl=0)


### Cross Platform

Use 'pip install pyrateshield' to install the package in a python environment of
your choice. Type 'pyrateshield' to start the application. Pyrateshield 
requires python version 3.8 or later.

Python savy users can also install directly from our [repository](https://bitbucket.org/MedPhysNL/pyrateshield).


When using an anaconda environment and having spyder installed within that 
environment may cause issues with spyder. Best practice is not to install 
pyrateshield and spyder within the same anaconda environment.A workaround could 
be reinstalling pyqt5 after installing pyrateshield('pip install pyqt5==version', 
with version the required version by spyder). 

### Examples

Pyrateshield projects can be saved as a .zip file. There are a few examples 
available on the repository. The example zip files can be directly downloaded
from the link below:

[examples](https://www.dropbox.com/sh/rjofsy53939d7a9/AADySfJ7aBpxDc5DMdYxTiSua?dl=0)

There is no need to extract the .zip files. In pyrateshield select load form 
the toolbar and select the .zip file to open the project.

### Legacy

Older version of pyrateshield use .psp files to store projects. They can still 
be read by later version of pyrateshield and saved as the newer .zip files

## Using Pyrateshield

Pyrateshield has a toolbar with Icons on top. On the left is a toolbox where different
properties of pyrateshield elements (such as sources and walls) can be inspected and
changed.

### Floorplan

A typical project starts with defining a floorplan. All elements (walls, sources, 
critical points) are drawn on a floorplan. The floorplan is a (bitmap) image and 
can be loaded by clicking on the Image icon in the toolbar.

Since the floorplan image is just a bitmap image a scale needs to be defined to 
translate pixels in to a real world distance. 'Select Pixel Size [cm]' in the 
toolbox on the left. 

The pixel size can be set by hand or by a measurement on the floor plan image. 
Measurement is done by drawing a line between two points for which the real 
world distance in cm is known.


### NM Sources

By clicking in the toolbar on Source NM icon a Nuclear Medicine source can be added 
to the floorplan. Click on the floorplan to position the new Nuclear Medicine Source.

A Nuclear Medicine Source has the following properties:

Property|Description
--------|-----------
Name| Name of the source 
Number of exams| Number of times for which the source is present in the room (per year)
Activity [MBq]| Activity of the Source in MBq
Isotope| Isotope
Self shielding| Self shielding of source (None, Body or factor)
Factor| Manual self selfshielding or correction factor (available when Self shielding is set to Factor)
Duration [h]| Duration for which a source is present in the room
Apply decay correction| Correct for physical decay during duration for which the source is present
Clearance Model| Select biological clearance model name (See section Clearance)
Position| Position in cm of the source on the floorplan
Enabled| When unchecked source is disabled and excluded from calculations







### Contact 

Authors:

Marcel Segbers (m.segbers@erasmusmc.nl)
Rob van Rooij (r.vanrooij-3@umcutrecht.nl)

Feature requests and bug reports please use the issue tracker of the repository:

https://bitbucket.org/MedPhysNL/pyrateshield
