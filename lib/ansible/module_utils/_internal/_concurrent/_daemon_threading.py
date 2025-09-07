



                                                                                                                                 



from __future__ import annotations as _annotations



import threading as _threading

import typing as _t





class _DaemonThread(_threading.Thread):

    



    def __init__(self, *args, daemon: bool | None = None, **kwargs) -> None:

        super().__init__(*args, daemon=daemon or True, **kwargs)



    def join(self, timeout=None) -> None:

        





Thread = _DaemonThread                                                      





def __getattr__(name: str) -> _t.Any:

    

    return getattr(_threading, name)

