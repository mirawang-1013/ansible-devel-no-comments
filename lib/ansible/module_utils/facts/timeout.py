                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import multiprocessing

import multiprocessing.pool as mp



                                                   

                                  



GATHER_TIMEOUT = None

DEFAULT_GATHER_TIMEOUT = 10





class TimeoutError(Exception):

    pass





def timeout(seconds=None, error_message="Timer expired"):

    

    def decorator(func):

        def wrapper(*args, **kwargs):

            timeout_value = seconds

            if timeout_value is None:

                timeout_value = globals().get('GATHER_TIMEOUT') or DEFAULT_GATHER_TIMEOUT



            pool = mp.ThreadPool(processes=1)

            res = pool.apply_async(func, args, kwargs)

            pool.close()

            try:

                return res.get(timeout_value)

            except multiprocessing.TimeoutError:

                                                                                   

                raise TimeoutError(f'{error_message} after {timeout_value} seconds')

            finally:

                pool.terminate()



        return wrapper



                                                                         

                                                                            

                                                                           

                                                                   

    if callable(seconds):

        func = seconds

        seconds = None

        return decorator(func)



                                                                       

                                                              



    return decorator

