# -*- coding: utf-8 -*-
"""
Created on Tue Jan  4 12:35:49 2022

@author: Marcel
"""
import functools

class MyDecorator:
    def __init__(self, func):
        functools.update_wrapper(self, func)
        self.func = func
        self.num_calls = 0

    def __call__(self, *args, **kwargs):
        
        return self.func(*args, **kwargs)        
def my_decorator(func):
    def inner():
        print('Before Starting Function')
        func()
        print('End Starting function')
class Test:
    @my_decorator
    def item1(self):
        return 1
    
    def item2(self):
        return 2
    