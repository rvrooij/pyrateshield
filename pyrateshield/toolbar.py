from PyQt5.QtWidgets import QToolBar, QAction, QMainWindow, QApplication
from PyQt5.QtCore import Qt
import qtawesome
from PyQt5.QtGui import QIcon
import os
from functools import partial

from pyrateshield import Observable, labels

class Toolbar(QToolBar, Observable):
    
    # only display the buttons we need
    EVENT_TOOLBUTTON_CLICK = 'event_toolbutton_click'
    _checkable_tools = None
    
    pyrateshield_dict = {'source_nm': labels.SOURCES_NM,
                         'source_ct': labels.SOURCES_CT,
                         'source_xray': labels.SOURCES_XRAY,
                         'critical_point': labels.CRITICAL_POINTS,
                         'wall': labels.WALLS,
                         'move': labels.FLOORPLAN,
                         'calculator': 'calculator',
                         'dosemap_style': 'dosemap_style',
                         'isotopes': labels.ISOTOPES}
    
    toolitems = (
        
        #('Back', 'Back to previous view', 'back', 'back'), 
        #('Forward', 'Forward to next view', 'forward', 'forward'), 
        #(None, None, None, None), 
        (labels.PYSHIELD, 'Pyshield dosemap', 'icon', 'pyshield', True, False),
        (labels.RADTRACER, 'Radtracer dosemap', 'icon', 'radtracer', True, False),
        ('New', 'Start a new empty project', 'mdi.new-box', 'new', True, False),
        ('Image', 'Load floorplan image from disk', 'mdi.file-image', 'load_image', True, False),
        ('Floorplan', 'Show floorplan whithout dosemap', 'mdi.floor-plan', 'refresh', True, False),
        
        [None]*6, 
        ('Reset', 'Reset zoom/pan', 'mdi.arrow-expand', 'home', True, False), 
        ('Pan', 'Left button pans, Right button zooms\nx/y fixes axis, CTRL fixes aspect', 'mdi.pan', 'pan', True, True), 
        ('Zoom', 'Zoom to rectangle\nx/y fixes axis, CTRL fixes aspect', 'mdi.magnify-scan', 'zoom', True, True), 
        ('Move', 'Move all items on floorplan', 'mdi.arrow-all', 'move', True, True),
        #(None, None, None, None), 
        #('Subplots', 'Configure subplots', 'subplots', 'configure_subplots'), 
        #(None, None, None, None), 
        
        
        [None]*6, 
        ('Source NM', 'Add NM source by mouse click', 'mdi.radioactive', 'source_nm', True, True),
        ('Source CT', 'Add CT source by mouse click', 'mdi.radiology-box-outline', 'source_ct', True, True),
        ('Source Xray', 'Add Xray source by mouse click', 'mdi.radiology-box-outline', 'source_xray', True, True),
        ('Wall', 'Draw new wall with mouse', 'mdi.wall', 'wall', True, True),
        ('Critical Point', 'Add critical point by mouse click', 'mdi.map-marker-alert-outline', 'critical_point', True, True),
        
        
        ('Delete', 'Delete selected item', 'mdi.trash-can-outline', 'delete', True, False),
        [None]*6, 
        
        #('Side Panel', 'Show/hide side panel', 'mdi.file-document-outline', 'side_panel'),
        
        

        
        ('Snapshot', 'Save current view as image', 'mdi.camera-outline', 'save_figure', True, False),
        ('Load', 'Load project from disk', 'mdi.folder-open-outline', 'load_project', True, False),
        ('Save', 'Save project', 'mdi.content-save-outline', 'save_project', True, False),
        ('Save As', 'Save project as ...', 'mdi.content-save-edit-outline', 'save_project_as', True, False),
        [None]*6, 
        ('Calculator', 'Calculate Transmission for a shielding', 'mdi.calculator', 'calculator', True, False),
        ('Dosemap style', 'Edit style setting for the dose map display', 'mdi.palette', 'dosemap_style', True, False),
        ('Isotopes', 'View isotopes implemented by pyrateshield', 'mdi.atom', 'isotopes', True, False)
       
    )
    
    def __init__(self):
        QToolBar.__init__(self)
        Observable.__init__(self)
        
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setStyleSheet("border-bottom: 0px; border-top: 0px;")
        self.populate_toolbar()
        
    def populate_toolbar(self):
        self._actions = {}
        for item in self.toolitems:
            print(item)
            label, description, icon_name, tool_name, enabled, checkable = item
            
            if label is None:
                self.addSeparator()
            else:
                icon = self.icon(icon_name)
                
                action = self.addAction(icon, label)
                action.setToolTip(description)
                action.setEnabled(enabled)
                action.setCheckable(checkable)
                if checkable:
                    style = 'QToolButton:checked { background-color: darkgray }'
                else:
                    style = 'QToolButton:pressed { background-color: darkgray }'
                
                self.widgetForAction(action).setStyleSheet(style)
                
                cbk = partial(self.emit, self.EVENT_TOOLBUTTON_CLICK, tool_name)
                action.triggered.connect(cbk)
                
                self._actions[tool_name] = action
    
    def checkable_tools(self):
        if self._checkable_tools is None:
            self._checkable_tools = []
            for item in self.toolitems:
                _, _, _, tool_name, _, checkable = item
                if checkable:
                    self._checkable_tools.append(tool_name)
            
        return self._checkable_tools
    
    
    def emit(self, event, tool_name):
        print(tool_name)
        if tool_name not in self.checkable_tools():
            self.uncheck_all()
        else:
            self.uncheck_except(tool_name)
                
            
        super().emit(event, tool_name)
        
   
    def selected_tool(self):
        
        checked = [self.widgetForAction(self._actions[tool_name]).isChecked()\
                   for tool_name in self.checkable_tools()]
        if any(checked):
            return self.checkable_actions()[checked.index(True)]
        else:
            return None
        
    
            
            

    
        
    def uncheck_all(self):
        print('uncheck all')
        for tool_name in self.checkable_tools():
            
            widget = self.widgetForAction(self._actions[tool_name])
            widget.setChecked(False)
    
    def uncheck_except(self, tool_name):
        print('uncheck excpet', tool_name)
        for tool in self.checkable_tools():
            
            if tool_name == tool:
                print(too)
                continue
            widget = self.widgetForAction(self._actions[tool_name])
            
            widget.setChecked(False)
        
    
        
        
    
    def icon(self, name):
        if name == 'icon':
           
            icon = QIcon('../icon.ico')
        else:
            icon = qtawesome.icon(name)
        return icon
    
        
    #     for name, action in self._actions.items():
    #         widget = self.widgetForAction(action)
            
    #         if name in ('source_nm', 'source_ct', 'source_xray',
    #                     'critical_point', 'wall', 'zoom', 'pan', 'side_panel',
    #                     'move'):
           
    #             action.setCheckable(True)
    #             if name == 'side_panel':
    #                 action.setChecked(True)
    #             if name == 'save_project':
    #                 action.setEnabled(False)
                
    #             style = 'QToolButton:checked { background-color: darkgray }'
    #         else:
    #             style = 'QToolButton:pressed { background-color: darkgray }'
    #         widget.setStyleSheet(style)
            
    #         #if name in ('pyshield', 'radtracer', 'source_nm', 'source_ct', 'source_xray'):
            
    #         widget.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon);
            
        
    
    
    # def button_enabled(self, label, enabled):
    #     if label in self.pyrateshield_dict.values():
    #         label = dict([(value, key)\
    #                       for key, value in self.pyrateshield_dict.items()])[label]
        
    #     self._actions[label].setEnabled(enabled)
    
    
    # def button_checked(self, label, enabled):
    #     if label in self.pyrateshield_dict.values():
    #         label = dict([(value, key)\
    #                       for key, value in self.pyrateshield_dict.items()])[label]
        
    #     self._actions[label].setChecked(enabled)
    
        
    
    # def delete(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('delete', False))
    
    # def refresh(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('refresh', False))
        
        
    # def load_project(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('load_project', False))
        
    # def save_project_as(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('save_project_as', False))
        
    # def new(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('new', False))
        
    # def save_project(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('save_project', False))
        
    # def load_image(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('load_image', False))
        
    # def radtracer(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, (labels.RADTRACER, False))
        
    # def pyshield(self):
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK,  (labels.PYSHIELD, False))
    
    # @property
    # def selected_tool(self):
    #     selected_item = None
    #     for name, action in self._actions.items():
    #         if name == 'side_panel':
    #             continue
            
    #         if action.isChecked():
    #             if selected_item is not None:
    #                 raise RuntimeError() # debug purpuses
    #             elif name in ('zoom', 'pan'):
    #                 return name
    #             else:
    #                 selected_item = self.pyrateshield_dict[name]
    #     return selected_item
    
    # def tool_selected(self, toolname):
    #     checked = self._actions[toolname].isChecked()
    #     self.deselect_zoom_pan()
    #     if checked:
    #         self.select_checkable_tool(toolname)
    #     label = self.pyrateshield_dict[toolname]
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, (label, checked))
        
    # def source_nm(self):
    #     self.tool_selected('source_nm')
        
    # def source_ct(self):
    #     self.tool_selected('source_ct')
        
    # def source_xray(self):
    #     self.tool_selected('source_xray')
        
    # def wall(self):
    #     self.tool_selected('wall')
        
    # def critical_point(self):
    #     self.tool_selected('critical_point')
        
    # def calculator(self):
    #     self.tool_selected('calculator')
    
    # def dosemap_style(self):
    #     self.tool_selected('dosemap_style')
    
    # def isotopes(self):
    #     self.tool_selected('isotopes')
        
    # def side_panel(self):
    #     checked = self._actions['side_panel'].isChecked()
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('side_panel', checked))
        
    # def zoom(self):
    #     NavigationToolbar2QT.zoom(self)
    #     if self.mode == _Mode.ZOOM:
    #         self.deselect_model_items()
        
    # def pan(self):
    #     NavigationToolbar2QT.pan(self)
    #     if self.mode == _Mode.PAN:
    #         self.deselect_model_items()
            
    # def move(self):
    #     checked = self._actions['move'].isChecked()
    #     if checked:            
    #         QApplication.setOverrideCursor(Qt.SizeAllCursor)

    #     else:
    #         QApplication.restoreOverrideCursor()
        
    #     self.emit(self.EVENT_TOOLBUTTON_CLICK, ('move', checked))
        
    # def select_checkable_tool(self, toolname=None):
    #     self.logger.debug('Select Tool')
    #     for name in ('source_nm', 'source_ct', 'source_xray',
    #                  'wall', 'critical_point', 'move'):
    #         if toolname != name:
    #             self._actions[name].setChecked(False)
                
       
    
    # @property
    # def zoom_pan_selected(self):
    #     return self.mode in (_Mode.PAN, _Mode.ZOOM)
    
    # def deselect_zoom_pan(self):
    #     if self.mode == _Mode.PAN:
    #         self.pan()
    #     elif self.mode == _Mode.ZOOM:
    #         self.zoom()
    
    # def deselect_model_items(self):
    #     for action in ('source_ct', 'source_xray', 'source_nm',
    #                    'critical_point', 'wall', 'move'):
    #         self._actions[action].setChecked(False)
            
            
    # def deselect(self):
    #     self.deselect_zoom_pan()
    #     self.deselect_model_items()
if __name__ == '__main__':
    app = QApplication([])
    
    
    project = '../example_projects/SmallProject/project.zip'

    
    window = QMainWindow()
    toolbar = Toolbar()
    window.addToolBar(toolbar)
    toolbar.connect(None, toolbar.EVENT_TOOLBUTTON_CLICK, print)
    

    
    window.show()
    app.exec_()
    