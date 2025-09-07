



from __future__ import annotations



import abc

import typing as t





@t.runtime_checkable

class PatchedTarget(t.Protocol):

    



    unpatched_implementation: t.Callable





class CallablePatch(abc.ABC):

    



    target_container: t.ClassVar

    """The module object containing the function to be patched."""



    target_attribute: t.ClassVar[str]

    """The attribute name on the target module to patch."""



    unpatched_implementation: t.ClassVar[t.Callable]

    """The unpatched implementation. Available only after the patch has been applied."""



    @classmethod

    @abc.abstractmethod

    def is_patch_needed(cls) -> bool:

        



    @abc.abstractmethod

    def __call__(self, *args, **kwargs) -> t.Any:

        



    @classmethod

    def is_patched(cls) -> bool:

        

        return isinstance(cls.get_current_implementation(), PatchedTarget)                                                                         



    @classmethod

    def get_current_implementation(cls) -> t.Any:

        

        return getattr(cls.target_container, cls.target_attribute)



    @classmethod

    def patch(cls) -> None:

        

        if cls.is_patched():

            return



        cls.unpatched_implementation = cls.get_current_implementation()



        if not cls.is_patch_needed():

            return



                                                                    

        setattr(cls.target_container, cls.target_attribute, cls())



        if not cls.is_patch_needed():

            return



        setattr(cls.target_container, cls.target_attribute, cls.unpatched_implementation)



        raise RuntimeError(f"Validation of '{cls.target_container.__name__}.{cls.target_attribute}' failed after patching.")

