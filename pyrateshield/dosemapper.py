import multiprocessing
from multiprocessing.sharedctypes import Value as mpValue
import ctypes
import time
from queue import Empty
import labels

from pyrateshield.quickmap.dosemap import Radtracer


class Worker(multiprocessing.Process):
    def __init__(self, project_queue, source_queue, return_queue, update_flag, stop_flag):
        multiprocessing.Process.__init__(self)

        self.engine = None
        self.project_queue = project_queue
        self.source_queue = source_queue
        self.return_queue = return_queue
        self.update_flag = update_flag
        self.stop_flag = stop_flag
    
    def run(self):
        while not self.stop_flag.value:
            try:
                if self.update_flag.value:
                    new_project = self.project_queue.get(False)
                    engine_label = new_project.dose_map.engine                                  
                    if engine_label == labels.RADTRACER and self.engine.__class__ != Radtracer:
                        print(self.name, "initializing", labels.RADTRACER)
                        self.engine = Radtracer()
                    if engine_label == labels.PYSHIELD:# and self.engine.__class__ != Pyshield:
                        raise NotImplementedError
                        print(self.name, "initializing", labels.PYSHIELD)
                        self.engine = Pyshield()
                        
                    print(self.name, "updating project")
                    self.engine.update_project(new_project)
                    self.update_flag.value = False
                else:
                    source = self.source_queue.get(False)
                    self.return_queue.put( self.engine.calculate(source) )
            except Empty:
                time.sleep(0.1)
                            


class Dosemapper:
    def __init__(self, processes=None):
        self.project_queue = multiprocessing.Queue()
        self.source_queue = multiprocessing.Queue()
        self.return_queue = multiprocessing.Queue()
        self._workers = []
        self.start_workers(processes)
    
    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        self.stop_workers()
    
    def get_dosemap(self, project, sources=None):
        if sources is None:
            sources = project.sources_nm + project.sources_ct + project.sources_xray

        # Load the project
        for w in self._workers:
            w.update_flag.value = True
        for w in self._workers:
            self.project_queue.put(project)
        
        # Present the work        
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
            self.start_workers(processes - current_workers)
        elif processes < self.n_workers:
            self.stop_workers(self.n_workers - processes)
    
    
    def start_workers(self, processes=None):
        assert(processes >= 0)
        
        cpu_count = multiprocessing.cpu_count()
        if processes is None or processes > cpu_count:
            processes = cpu_count
        
        for i in range(processes):
            args = (
                self.project_queue,
                self.source_queue,
                self.return_queue,
                mpValue(ctypes.c_bool, False),
                mpValue(ctypes.c_bool, False),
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
        
            
