import multiprocessing
from multiprocessing.sharedctypes import Value as mpValue
import ctypes
import queue
import time
import psutil

from pyrateshield import labels, Logger

from pyrateshield.radtracer import radtracer
from pyrateshield.pyshield.engine import Engine

LOG_LEVEL = Logger.LEVEL_DEBUG
    

class Worker(multiprocessing.Process, Logger):
    def __init__(self, project_queue, source_queue, dosemap_queue, update_flag, stop_flag):
        multiprocessing.Process.__init__(self)
        Logger.__init__(self, log_level=LOG_LEVEL)

        self.project_queue = project_queue
        self.source_queue = source_queue
        self.dosemap_queue = dosemap_queue
        self.update_flag = update_flag
        self.stop_flag = stop_flag        
    
    def update_project(self):        
        if self.project.dosemap.engine == labels.PYSHIELD:
            #self.barriers = pyshield.Barriers.from_pyrateshield(self.project)
            self.pyshield_engine = Engine.from_pyrateshield(self.project)
    
    def get_dosemap(self, source):
        if self.project.dosemap.engine == labels.PYSHIELD:
            return self.pyshield_engine.source_dosemap(source)
            # return pyshield.Sources.from_pyrateshield(
            #             model=self.project,
            #             source=source, 
            #             barriers=self.barriers,
            #             ).get_dose_map()
        elif self.project.dosemap.engine == labels.RADTRACER:
            return radtracer.dosemap_single_source(source, self.project)
            
    def run(self):
        while not self.stop_flag.value:            
            try:
                sources = self.source_queue.get(timeout=0.1)
            except queue.Empty:
                sources = None
            
            if self.update_flag.value:
                self.project = self.project_queue.get()
                self.update_project()
                self.update_flag.value = False
                self.logger.info(f'{self.name}, Updated project')
        
            if sources is not None:                
                for source in sources:                    
                    self.dosemap_queue.put( self.get_dosemap(source) )
                    
        self.logger.info(f'{self.name}, Stopped')


class Dosemapper(Logger):
    def __init__(self, processes=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        self.source_queue = multiprocessing.Queue()
        self.dosemap_queue = multiprocessing.Queue()
        self._workers = []
        
        self.cpu_count = multiprocessing.cpu_count()        
        if processes is None:
            processes = max(1, self.cpu_count//2)
        self.set_workers(processes)
    
    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        self._stop_workers()
    
    def update_project(self, project):
        # Make sure all worker processes are done updating from a previous call
        # to this method before updating again.
        while any( w.update_flag.value for w in self._workers ):
            time.sleep(0.1)
        
        for w in self._workers:
            w.project_queue.put(project)
            w.update_flag.value = True
        
    def get_dosemap(self, project, sources=None):
        # Process all sources by default
        if sources is None:
            sources = list(project.sources_nm) + list(project.sources_ct) + list(project.sources_xray)
        
        # Exclude sources which are not set to Enabled
        sources = [src for src in sources if src.enabled]
        
        # Check if there is any work to be done
        if not len(sources):
            return None
        
                
        #This is a bit of a hack to ensure PyShield only receives NM sources,
        #and that sources with the same position are processed by the same worker.
        #This allows PyShield to benefit from caching.
        sources_non_nm = [src for src in sources if src.label != labels.SOURCES_NM]
        if project.dosemap.engine == labels.PYSHIELD:
            src_pos_dct = {}
            sources_nm = [src for src in sources if src not in sources_non_nm]
            for source in sources_nm:
                # Make a dictionary of source_positions and group the corresponding sources
                # I.e.: { (x,y,z): [src1, src2, src3 ], (x,y,z): [src4, src5, ... ] }
                src_pos_dct.setdefault(tuple(source.position), []).append(source)
            sources_grouped = [srcs for srcs in src_pos_dct.values()]
        else:
            sources_grouped = [[src] for src in sources]
        
        
        
        ### Experimental #FIXME
        # Check if enough memory will be available before starting computation
        # Expected memory consumption pyshield (empirically determined):
        # 250 bytes per grid-pixel per wall per unique source position
        mem_before = 0
        for w in self._workers:
            mem_before += psutil.Process(w.pid).memory_info().rss
        print(f"Memory usage before: {mem_before >> 20} MB") 
        
        if project.dosemap.engine == labels.PYSHIELD:
            estimated_mem = 250 * project.dosemap.grid_matrix_size**2 * len(project.walls) * len(sources_grouped)
            available = psutil.virtual_memory().available
            print(f"Estimated required memory: {int(estimated_mem)>>20} MB. Available: {int(available)>>20} MB.")
            if estimated_mem > available:
                print("Insufficient memory available...")
                #return None
        
                       
        self.update_project(project)
        
        for grp in sources_grouped:
            self.source_queue.put(grp)
        
        # Collect the results. Make sure to get as many results from the queue
        # as the number of sources
        nr_of_sources = sum(len(grp) for grp in sources_grouped)
                
        dosemap = None        
        update_dosemap = lambda dm: dm if dosemap is None else (dosemap + dm)
        
        for i in range(nr_of_sources):
            dosemap = update_dosemap( self.dosemap_queue.get() )        
        
        if project.dosemap.engine == labels.PYSHIELD and len(sources_non_nm):
            # Temporarily switch to RadTracer to process the non-NM sources
            print(f"Switching to RadTracer for {len(sources_non_nm)} non-NM sources")
            project.dosemap.engine = labels.RADTRACER
            dosemap = update_dosemap( self.get_dosemap(project, sources=sources_non_nm) )
            print("Done... Switching back to pyShield")
            project.dosemap.engine = labels.PYSHIELD
        
        
        ### Experimental #FIXME
        # To check if the expected memory requirement was realistic
        mem_after = 0
        for w in self._workers:
            mem_after += psutil.Process(w.pid).memory_info().rss
        print(f"Memory usage after: {mem_after >> 20} MB")
        print(f"Difference: {(mem_after-mem_before) >> 20} MB") 
        
        return dosemap        
    
    
    def get_criticical_points(self, project): #FIXME: dose values specified per source?

        import pandas as pd
        import numpy as np
        
        
        sources = list(project.sources_ct) + list(project.sources_xray)
        
        if project.dosemap.engine == labels.RADTRACER:
            
            sources += project.sources_nm
         
        # Exclude sources which are not set to Enabled
        sources = [src for src in sources if src.enabled]
        
        # Exclude points which are not set to Enabled
        crit_points = [point for point in project.critical_points\
                       if point.enabled]
            
        if len(crit_points) == 0:
            
            return pd.DataFrame(columns=['Name', 'Dose [mSv]', 'Dose corrected for occupancy [mSv]',
                                         'Occupancy factor'])
            
    
    
        
        # For each source, get a list of dose values corresponding to each critical point
        all_doses = [radtracer.pointdose_single_source(source, project) for source in sources]
        # For each critical point, sum the contributions of all sources
        sum_dose = np.array(all_doses).sum(axis=0)
        
        reports = []
        for i, crit_point in enumerate(crit_points):
            if len(sources) > 0:
                # return 0 when no sources are defined, resulted in error before
                dose = sum_dose[i]
            else:
                dose = 0
            report = {
                'Name': crit_point.name,
                'Dose [mSv]': dose,
                'Dose corrected for occupancy [mSv]': dose * crit_point.occupancy_factor,
                'Occupancy factor': crit_point.occupancy_factor}
            reports.append(report)
            
        report = pd.DataFrame(reports)
       
            
        if project.dosemap.engine == labels.PYSHIELD and len(project.sources_nm) > 0:
            reports = []
            pyshield_engine = Engine.from_pyrateshield(project, sources=project.sources_nm)
            for crit_point in crit_points:
                reports.append(pyshield_engine.calculate_critical_point(crit_point))
                
            pyshield_report = pd.DataFrame(reports)
            # add pyshield results to report
            for key in ('Dose corrected for occupancy [mSv]', 'Dose [mSv]'):
                report[key] += pyshield_report[key]
           
        return report
    
    
    @property
    def n_workers(self):
        return len(self._workers)
    
    
    def set_workers(self, processes):
        if processes > self.cpu_count:
            self.logger.info(f"Max nr of parallel processes: {self.cpu_count}")
            processes = self.cpu_count
        if processes < 0:
            processes = 0
        
        
        if processes > self.n_workers:
            self._start_workers(processes - self.n_workers)
        elif processes < self.n_workers:
            self._stop_workers(self.n_workers - processes)
    
    
    def _start_workers(self, processes=None):
        self.logger.info(f"Starting {processes} workers")
        
        for i in range(processes):
            project_queue = multiprocessing.Queue()
            stop_flag = mpValue(ctypes.c_bool, False)
            update_flag = mpValue(ctypes.c_bool, False)
            args = (
                project_queue,
                self.source_queue,
                self.dosemap_queue,
                update_flag,
                stop_flag,
            )
            p = Worker(*args)            
            self._workers.append(p)
            p.start()
        
        
    def _stop_workers(self, processes=None):
        if processes is None:
            processes = self.n_workers
        
        stopworkers = [self._workers.pop() for i in range(processes)]
                    
        for w in stopworkers:
            w.stop_flag.value = True
        for w in stopworkers: 
            w.join()
        time.sleep(0.1)
        for w in stopworkers:
            if w.is_alive():
                self.logger.info("Stil alive")
            w.close()
        
            
if __name__ == "__main__":
    from pyrateshield.model import Model
    import timeit
    import time
    #model = Model.load_from_project_file('/Users/marcel/git/pyrateshield/example_projects/LargeProject/large_project.psp')
    model = Model.load_from_project_file('../example_projects/LargeProject/large_project.psp')
    #model = Model.load_from_project_file('../example_projects/SmallProject/project.psp')
    model.dosemap.grid_matrix_size = 120
    
    with Dosemapper() as dm:        
        model.dosemap.engine = labels.PYSHIELD
        print("PyShield", timeit.timeit(lambda: dm.get_dosemap(model), number=1) )
    
        time.sleep(1) 
        print()
        
        model.dosemap.engine = labels.RADTRACER
        print("Radtracer", timeit.timeit(lambda: dm.get_dosemap(model), number=1) )

    from pyshield import Sources
    sources = Sources.from_pyrateshield(model)
    print("Pyshield single CPU:", end=" ", flush=True)
    print(timeit.timeit(lambda: sources.get_dosemap(), number=1) )
    
    
    
    

