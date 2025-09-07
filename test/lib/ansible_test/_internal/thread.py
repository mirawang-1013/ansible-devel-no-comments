



from __future__ import annotations



import collections.abc as c

import contextlib

import functools

import sys

import threading

import queue

import typing as t





class WrappedThread(threading.Thread):

    



    def __init__(self, action: c.Callable[[], t.Any], name: str) -> None:

        super().__init__()

        self._result: queue.Queue[t.Any] = queue.Queue()

        self.action = action

        self.result = None

        self.name = name



    def run(self) -> None:

        

                                                                                                  

                                                                                 

                                       

        try:

            self._result.put((self.action(), None))

                                                       

        except:        

            self._result.put((None, sys.exc_info()))



    def wait_for_result(self) -> t.Any:

        

        result, exception = self._result.get()



        if exception:

            raise exception[1].with_traceback(exception[2])



        self.result = result



        return result





def mutex[TCallable: t.Callable[..., t.Any]](func: TCallable) -> TCallable:

    

    lock = threading.Lock()



    @functools.wraps(func)

    def wrapper(*args, **kwargs):

        

        with lock:

            return func(*args, **kwargs)



    return wrapper                                                                                            





__named_lock = threading.Lock()

__named_locks: dict[str, threading.Lock] = {}





@contextlib.contextmanager

def named_lock(name: str) -> c.Iterator[bool]:

    

    with __named_lock:

        if lock_instance := __named_locks.get(name):

            first = False

        else:

            first = True

            lock_instance = __named_locks[name] = threading.Lock()



    with lock_instance:

        yield first

