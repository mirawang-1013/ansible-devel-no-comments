                                                                

                                                                                                          

"""Collections ABC import shim.

Use `collections.abc` instead.
This module exists only for backwards compatibility.
"""



from __future__ import annotations



                                                                                                   

                                                                                                 

from collections.abc import (                                 

    MappingView,

    ItemsView,

    KeysView,

    ValuesView,

    Mapping, MutableMapping,

    Sequence, MutableSequence,

    Set, MutableSet,

    Container,

    Hashable,

    Sized,

    Callable,

    Iterable,

    Iterator,

)



from ansible.module_utils.common import warnings as _warnings





_warnings.deprecate(

    msg="The `ansible.module_utils.common._collections_compat` module is deprecated.",

    help_text="Use `collections.abc` from the Python standard library instead.",

    version="2.24",

)

