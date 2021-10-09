from pyrateshield import Logger
import multiprocessing
from multiprocessing.sharedctypes import Value as mpValue
import ctypes
import time
from queue import Empty
from pyshield import Pyshield
from pyrateshield import labels
from pyrateshield.radtracer.dosemap import Radtracer

LOG_LEVEL = Logger.LEVEL_DEBUG

class Worker(multiprocessing.Process, Logger):
    def __init__(self, project_queue, source_queue, return_queue, update_flag, stop_flag):
        multiprocessing.Process.__init__(self)
        Logger.__init__(self, log_level=LOG_LEVEL)

        self.engine = None
        self.project_queue = project_queue
        self.source_queue = source_queue
        self.return_queue = return_queue
        self.update_flag = update_flag
        self.stop_flag = stop_flag
    
    def set_engine(self, engine_label):
        if engine_label == labels.RADTRACER and not isinstance(self.engine, Radtracer):
            self.engine = Radtracer()
            self.logger.info('f{self.name}, Initialized, {labels.RADTRACER}')
        if engine_label == labels.PYSHIELD and not isinstance(self.engine, Pyshield):
            self.engine = Pyshield()
            self.logger.info('f{self.name}, Initialized, {labels.PYSHIELD}')
            
    def run(self):
        self.logger.info(f'{self.name}, Started')
        while not self.stop_flag.value:
            try:
                sources = self.source_queue.get(timeout=0.1)
            except Empty:
                sources = None
            
            if self.update_flag.value:
                project = self.project_queue.get()  
                #self.update_flag.value = False
                self.set_engine(project.dosemap.engine)
                self.engine.update_project(project)
                self.update_flag.value = False
                self.logger.info(f'{self.name}, Updated project')
        
            if sources is not None:
                #print(self.name, "Running", len(sources), "sources" if len(sources)>1 else "source", "with", self.engine.__class__.__name__)
                for source in sources:
                    self.return_queue.put( self.engine.calculate(source) )
                    
        self.logger.info('{self.name}, Stopped')
    


class Dosemapper(Logger):
    def __init__(self, processes=None):
        Logger.__init__(self, log_level=LOG_LEVEL)
        self.source_queue = multiprocessing.Queue()
        self.return_queue = multiprocessing.Queue()
        self._workers = []
        
        if processes is None:
            processes = multiprocessing.cpu_count()
            
        self.start_workers(processes)
    
    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        self.stop_workers()
    
    def update_project(self, project, wait=False):
        '''
        Initialise the engines in the worker processes with the new or modified
        project.
        
        Setting the `wait` keyword argument to True makes this method block
        until the workers are done initializing.
        '''
        
        # Make sure all worker processes are done updating from a previous call
        # to this method before updating again.
        while any( w.update_flag.value for w in self._workers ):
            time.sleep(0.1)
        
        for w in self._workers:
            w.project_queue.put(project)
            w.update_flag.value = True
        
        if wait:
            # Wait until all processes have set the update_flag back to False
            while any( w.update_flag.value for w in self._workers ):
                time.sleep(0.1)
        
    def get_dosemap(self, project, sources=None, update_project=True):
        # Process all sources by default
        if sources is None:
            sources = list(project.sources_nm) + list(project.sources_ct) + list(project.sources_xray)
        
        # Check if there is any work to be done
        if not len(sources):
            return None
        
        
        #This is a bit of a hack to ensure PyShield only receives NM sources,
        #and that sources with the same position are processed by the same worker.
        #This allows PyShield to benifit from caching.
        sources_non_nm = [src for src in sources if not hasattr(src, "isotope")]
        if project.dosemap.engine == labels.PYSHIELD:
            src_pos_dct = {}
            sources_nm = [src for src in sources if hasattr(src, "isotope")]
            for source in sources_nm:
                # Make a dictionary of source_positions and group the corresponding sources
                # I.e.: { (x,y,z): [src1, src2, src3 ], (x,y,z): [src4, src5, ... ] }
                src_pos_dct.setdefault(tuple(source.position), []).append(source)
            sources_grouped = [srcs for srcs in src_pos_dct.values()]
        else:
            sources_grouped = [[src] for src in sources]
        
        
        if update_project:
            self.update_project(project)
        
        for grp in sources_grouped:
            self.source_queue.put(grp)
        
        # Collect the results. Make sure to get as many results from the queue
        # as the number of sources
        nr_of_sources = sum(len(grp) for grp in sources_grouped)        
        dosemap = self.return_queue.get()
        for i in range(nr_of_sources-1):
            dosemap += self.return_queue.get()
        
        
        if project.dosemap.engine == labels.PYSHIELD and len(sources_non_nm):
            # Temporarily switch to RadTracer to process the non-NM sources
            self.logger.info(f"Switching to RadTracer for {len(sources_non_nm)} non-NM sources")
            project.dosemap.engine = labels.RADTRACER
            dosemap += self.get_dosemap(project, sources=sources_non_nm)
            self.logger.info("Done... Switching back to pyShield")
            project.dosemap.engine = labels.PYSHIELD
            self.update_project(project, wait=True)
        
        return dosemap        
    
    @property
    def n_workers(self):
        return len(self._workers)
    
    def set_workers(self, processes):        
        if processes > self.n_workers:
            self.start_workers(processes - self.n_workers)
        elif processes < self.n_workers:
            self.stop_workers(self.n_workers - processes)
    
    
    def start_workers(self, processes=None):
        assert(processes >= 0)
        self.logger.info(f"Starting {processes} workers")
        
        for i in range(processes):
            project_queue = multiprocessing.Queue()
            stop_flag = mpValue(ctypes.c_bool, False)
            update_flag = mpValue(ctypes.c_bool, False)
            args = (
                project_queue,
                self.source_queue,
                self.return_queue,
                update_flag,
                stop_flag,
            )
            p = Worker(*args)            
            self._workers.append(p)
            p.start()
        
        
    def stop_workers(self, processes=None):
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
        dm.update_project(model, wait=True)
        print("PyShield", timeit.timeit(lambda: dm.get_dosemap(model, update_project=False), number=1) )
    
        time.sleep(1) 
        print()
        
        model.dosemap.engine = labels.RADTRACER
        dm.update_project(model, wait=True)
        print("Radtracer", timeit.timeit(lambda: dm.get_dosemap(model, update_project=False), number=1) )

    from pyshield import Sources
    sources = Sources.from_pyrateshield(model)
    print("Pyshield single CPU:", end=" ", flush=True)
    print(timeit.timeit(lambda: sources.get_dosemap(), number=1) )
    
    
    
    

