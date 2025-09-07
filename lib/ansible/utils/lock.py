                                                

                                                                                            



from __future__ import annotations



from functools import wraps





def lock_decorator(attr='missing_lock_attr', lock=None):

    

    def outer(func):

        @wraps(func)

        def inner(*args, **kwargs):

                                               

                                                 

            if lock is None:

                _lock = getattr(args[0], attr)

            else:

                _lock = lock

            with _lock:

                return func(*args, **kwargs)

        return inner

    return outer

