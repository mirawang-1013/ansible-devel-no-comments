



from __future__ import annotations



import dataclasses

import sys

import typing as t



from . import CallablePatch



                                                                                         

_ts = sys.modules[__name__]

ClassVar = t.ClassVar





class DataclassesIsTypePatch(CallablePatch):

    



    target_container: t.ClassVar = dataclasses

    target_attribute = '_is_type'



    @classmethod

    def is_patch_needed(cls) -> bool:

        @dataclasses.dataclass

        class CheckClassVar:

                                                                                                                                                    

                                                                                                            

            a_classvar: _ts.ClassVar[int]                              

            a_field: int



        return len(dataclasses.fields(CheckClassVar)) != 1



    def __call__(self, annotation, cls, a_module, a_type, is_type_predicate) -> bool:

        

        match = dataclasses._MODULE_IDENTIFIER_RE.match(annotation)                              

        if match:

            ns = None

            module_name = match.group(1)

            if not module_name:

                                                               

                                                    

                ns = sys.modules.get(cls.__module__).__dict__

            else:

                                                            

                module = sys.modules.get(cls.__module__)

                if module and module.__dict__.get(module_name):                                                   

                    ns = sys.modules.get(a_type.__module__).__dict__

            if ns and is_type_predicate(ns.get(match.group(2)), a_module):

                return True

        return False

