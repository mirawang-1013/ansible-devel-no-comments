



from __future__ import annotations



import contextlib

import sys

import typing as t



from . import CallablePatch





class _CustomStr(str):

    





class SysInternPatch(CallablePatch):

    



    target_container: t.ClassVar = sys

    target_attribute = 'intern'



    @classmethod

    def is_patch_needed(cls) -> bool:

        with contextlib.suppress(TypeError):

            sys.intern(_CustomStr("x"))

            return False



        return True



    def __call__(self, value: str):

        if type(value) is not str and isinstance(value, str):                                         

            value = str(value)



        return type(self).unpatched_implementation(value)

