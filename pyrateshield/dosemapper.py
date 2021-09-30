import multiprocessing
from multiprocessing.sharedctypes import Value as mpValue
import ctypes
import time
from queue import Empty
from pyshield import Pyshield
from pyrateshield import labels
from pyrateshield.radtracer.dosemap import Radtracer


class Worker(multiprocessing.Process):
    def __init__(self, project_queue, source_queue, return_queue, update_flag, stop_flag):
        multiprocessing.Process.__init__(self)

        self.engine = None
        self.project_queue = project_queue
        self.source_queue = source_queue
        self.return_queue = return_queue
        self.update_flag = update_flag
        self.stop_flag = stop_flag
    
    def set_engine(self, engine_label):
        print(f'Running engine {engine_label}')
        if engine_label == labels.RADTRACER and not isinstance(self.engine, Radtracer):
            self.engine = Radtracer()
            print(self.name, "Initialized", labels.RADTRACER)
        if engine_label == labels.PYSHIELD and not isinstance(self.engine, Pyshield):
            self.engine = Pyshield()
            print(self.name, "Initialized", labels.PYSHIELD)
            
    def run(self):
        while not self.stop_flag.value:
            try:
                sources = self.source_queue.get(timeout=0.1)
            except Empty:
                sources = None
            
            if self.update_flag.value:
                project = self.project_queue.get()  
                #self.update_flag.value = False
                self.set_engine(project.dose_map.engine)
                self.engine.update_project(project)
                self.update_flag.value = False
                print(self.name, "Updated project")
        
            if sources is not None:
                for source in sources:
                    self.return_queue.put( self.engine.calculate(source) )



class Dosemapper:
    def __init__(self, processes=None):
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
        # to this method before updating again. Only happens when called in
        # quick succession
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
        if sources is None:
            sources = project.sources_nm + project.sources_ct + project.sources_xray            

        #FIXME Beetje een hack voor pyShield caching om te zorgen dat bronnen
        #      op dezelfde positie door dezelfde worker process worden opgepakt
        if len(sources) and not isinstance(sources[0], list):
            sources = [[src] for src in sources]
        
        # Check if there is any work to be done
        if not len(sources[0]):
            return None
        
        if update_project:
            self.update_project(project)
        
        for source in sources:
            self.source_queue.put(source)
        
        # Collect the results. Make sure to get as many results from the queue
        # as the number of sources
        nr_of_sources = sum(len(lst) for lst in sources)        
        dosemap = self.return_queue.get()
        for i in range(nr_of_sources-1):
            dosemap += self.return_queue.get()
        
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
        
        for w in self._workers:
            w.is_alive()
        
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
                print("Stil alive")
            w.close()
        
            
if __name__ == "__main__":
    from pyrateshield.model import Model
    import timeit

    import time
    #model = Model.load_from_project_file('/Users/marcel/git/pyrateshield/example_projects/LargeProject/large_project.psp')
    model = Model.load_from_project_file('../example_projects/LargeProject/large_project.psp')
    model.dose_map.grid_matrix_size = 120
    
    src_pos_dct = {}
    for source in model.sources_nm:
        src_pos_dct.setdefault(tuple(source.position), []).append(source)
    sources = [srcs for srcs in src_pos_dct.values()]
    
    print("Got all sources?", len(model.sources_nm) == sum([len(srcs) for srcs in sources]) )
    
    with Dosemapper(4) as dm:        
        model.dose_map.engine = labels.PYSHIELD
        dm.update_project(model, wait=True)
        
        if 0:
            print("Pyshield normal")
            print( timeit.timeit(lambda: dm.get_dosemap(model, sources=model.sources_nm, update_project=False), number=1) )
        
        else:
            print("Pyshield caching")
            print( timeit.timeit(lambda: dm.get_dosemap(model, sources=sources, update_project=False), number=1) )
    
        
        time.sleep(1)        
        model.dose_map.engine = labels.RADTRACER
        dm.update_project(model, wait=True)        
        print("Radtracer")
        print( timeit.timeit(lambda: dm.get_dosemap(model, sources=model.sources_nm, update_project=False), number=1) )

    from pyshield import Sources
    
    model = Model.load_from_project_file('/Users/marcel/git/pyrateshield/example_projects/LargeProject/large_project.psp')
    print('Pyshield single CPU')
    sources = Sources.from_pyrateshield(model)
    time_pyshield_single_cpu = timeit.timeit(lambda: sources.get_dose_map(), number=1)
    
    
    
    print('Pyshield:')
    model.dose_map.engine = labels.PYSHIELD
    time_pyshield = timeit.timeit(lambda: Dosemapper().get_dosemap(model, sources=model.sources_nm), number=1)
    # print('Radtracer:')
    # model.dose_map.engine = labels.RADTRACER
    # time_radtracer = timeit.timeit(lambda: Dosemapper().get_dosemap(model, sources=model.sources_nm), number=1)
    

    
    

