from PyQt5.QtWidgets import QToolBar, QAction, QMainWindow, QApplication
from PyQt5.QtCore import Qt, pyqtSignal
import qtawesome
from PyQt5.QtGui import QIcon
import os
import yaml
from functools import partial

from pyrateshield import labels

class Toolbar(QToolBar):
    buttonClick = pyqtSignal(str)
    # only display the buttons we need
    # EVENT_TOOLBUTTON_CLICK = 'event_toolbutton_click'
    _toolbutton_style = Qt.ToolButtonTextUnderIcon
    
    # explicit naming to easily catch events
    PYSHIELD = 'pyShield'
    RADTRACER = 'Radtracer'
    NEW = 'New'
    IMAGE = 'Image'
    FLOORPLAN = 'Floorplan'
    SEPERATOR = 'Seperator'
    RESET = 'Reset'
    PAN = 'Pan'
    ZOOM = 'Zoom'
    MOVE = 'Move'
    SOURCE_NM = 'NM'
    SOURCE_CT = 'CT'
    SOURCE_XRAY = 'Xray'
    WALL = 'Wall'
    CRITICAL_POINT = 'Point'
    DELETE = 'Del'
    SNAPSHOT = 'Snap'
    LOAD = 'Load'
    SAVE = 'Save'
    SAVE_AS = 'Save As'
    CALCULATOR = 'Calc'
    DOSEMAP_STYLE = 'Style'
    ISOTOPES = 'Isotopes'

    def __init__(self):
        QToolBar.__init__(self)
      
        
        self.setToolButtonStyle(self._toolbutton_style)
        #self.setStyleSheet("border-bottom: 0px; border-top: 0px;")
        self.populate_toolbar()
        
    def get_layout(self):
        try:
            folder = os.path.split(__file__)[0]
        except:
            folder = os.getcwd()
            
        file = os.path.join(folder, 'toolbar.yml')
        return yaml.safe_load(open(file))
        
    def enable_tool(self, label, enable):
        self._actions[label].setEnabled(enable)
    
    
    def populate_toolbar(self):
        layout = self.get_layout()
        self._actions = {}
        self._checkable_tools = []
        for item in layout:
            if item[labels.LABEL] == self.SEPERATOR:
                self.addSeparator()
            else:
                icon = self.icon(item[labels.ICON])
                action = self.addAction(icon, item[labels.LABEL])
                action.setToolTip(item[labels.TOOILTIP])                
                action.setCheckable(item[labels.CHECKABLE])
                if item[labels.CHECKABLE]:
                    self._checkable_tools += [item[labels.LABEL]]
                
                cbk = partial(self.emit, item[labels.LABEL])
                action.triggered.connect(cbk)
                self._actions[item[labels.LABEL]] = action
                
                
    def icon(self, name):
        if name == 'icon':
           
            icon = QIcon('../icon.ico')
        else:
            icon = qtawesome.icon(name)
        return icon
    
    def emit(self, tool_name):

        if tool_name in self._checkable_tools:
            self.uncheck_all(except_tool=tool_name)
        else:
            self.uncheck_all()
            
        self.buttonClick.emit(tool_name)
        
   
    def selected_tool(self):
        for name in self._checkable_tools:
            widget = self.widgetForAction(self._actions[name]) 
            if widget.isChecked():
                return name
        

    def uncheck_all(self, except_tool=None):        
        for tool_name in self._checkable_tools:            
            if tool_name == except_tool:
                continue
            
            widget = self.widgetForAction(self._actions[tool_name])            
            widget.setChecked(False)

    
    
    

if __name__ == '__main__':
    app = QApplication([])
    
    
    project = '../example_projects/SmallProject/project.zip'

    
    window = QMainWindow()
    toolbar = Toolbar()
    window.addToolBar(toolbar)

    

    
    window.show()
    app.exec_()
    