                                    

                                                                                                          



from __future__ import annotations



import contextlib

import contextvars



                                                                                    

from ..compat import typing as t





class AmbientContextBase:

    



    __slots__ = ('_contextvar_token',)



                                                                                                                                                           

                                                                                                                                        

                                                                              

                                                                                                              



    _contextvar: t.ClassVar[contextvars.ContextVar]                                                                                                        

    _contextvar_token: contextvars.Token



    def __init_subclass__(cls, **kwargs) -> None:

        cls._contextvar = contextvars.ContextVar(cls.__name__)



    @classmethod

    def when(cls, condition: bool, /, *args, **kwargs) -> t.Self | contextlib.nullcontext:

        

        return cls(*args, **kwargs) if condition else contextlib.nullcontext()



    @classmethod

    def current(cls, optional: bool = False) -> t.Self | None:

        

        try:

            return cls._contextvar.get()

        except LookupError:

            if optional:

                return None



            raise ReferenceError(f"A required {cls.__name__} context is not active.") from None



    def __enter__(self) -> t.Self:

                                                     

        self._contextvar_token = self.__class__._contextvar.set(self)

        return self



    def __exit__(self, exc_type, exc_val, exc_tb) -> None:

        self.__class__._contextvar.reset(self._contextvar_token)

        del self._contextvar_token

