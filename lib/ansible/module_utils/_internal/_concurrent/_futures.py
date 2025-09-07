



from __future__ import annotations



import concurrent.futures

import types



from . import _daemon_threading





class DaemonThreadPoolExecutor(concurrent.futures.ThreadPoolExecutor):

    



    atc = concurrent.futures.ThreadPoolExecutor._adjust_thread_count



                                                                                        

    _adjust_thread_count = types.FunctionType(atc.__code__, atc.__globals__.copy(), name=atc.__name__, argdefs=atc.__defaults__, closure=atc.__closure__)

                                                                                                        

    _adjust_thread_count.__globals__.update(threading=_daemon_threading)



    del atc                                          

