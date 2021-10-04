from pyrateshield.model import Model, PandasModel

class CriticalPointReportController:
    def __init__(self, view=None, model=None, controller=None):
        self.view = view
        self.model = model
        self.controller = controller
        
        callback = self.calculate_critical_points
        button = self.view.critical_point_button
        button.clicked.connect(callback)
        
    def calculate_critical_points(self):
        pd_report = self.model.get_criticical_points()
        table_model = PandasModel(pd_report)
        
        self.view.table_view.setModel(table_model)
        

        
      