from __future__ import annotations



import typing as t





class FilterModule:

    def filters(self) -> dict[str, t.Callable]:

        raise NotImplementedError()                                                                                    

