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
                source = self.source_queue.get(timeout=0.1)
            except Empty:
                source = None
            
            if self.update_flag.value:
                project = self.project_queue.get()  
                self.update_flag.value = False           
                self.set_engine(project.dose_map.engine)
                self.engine.update_project(project)
                print(self.name, "Updated project")
        
            if source is not None:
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
    
    def update_project(self, project):
        for w in self._workers:
            w.project_queue.put(project)
            w.update_flag.value = True
        
    def get_dosemap(self, project, sources=None, update_project=True):
        if sources is None:
            sources = project.sources_nm + project.sources_ct + project.sources_xray

        if update_project:
            self.update_project(project)
        
        for source in sources:
            self.source_queue.put(source)
        
        # Collect results
        dosemap = self.return_queue.get()
        
        for i in range(len(sources)-1):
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
    

    
    