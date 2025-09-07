                                      

                                                                                            



"""
Hold command line arguments for use in other modules
"""

from __future__ import annotations



from abc import ABCMeta

from collections.abc import Container, Mapping, Sequence, Set



from ansible.module_utils._internal import _no_six

from ansible.module_utils.common.collections import ImmutableDict

from ansible.utils.singleton import Singleton





def _make_immutable(obj):

    

    if isinstance(obj, (str, bytes)):

                                                       

        return obj

    elif isinstance(obj, Mapping):

        temp_dict = {}

        for key, value in obj.items():

            if isinstance(value, Container):

                temp_dict[key] = _make_immutable(value)

            else:

                temp_dict[key] = value

        return ImmutableDict(temp_dict)

    elif isinstance(obj, Set):

        temp_set = set()

        for value in obj:

            if isinstance(value, Container):

                temp_set.add(_make_immutable(value))

            else:

                temp_set.add(value)

        return frozenset(temp_set)

    elif isinstance(obj, Sequence):

        temp_sequence = []

        for value in obj:

            if isinstance(value, Container):

                temp_sequence.append(_make_immutable(value))

            else:

                temp_sequence.append(value)

        return tuple(temp_sequence)



    return obj





class _ABCSingleton(Singleton, ABCMeta):

    

    pass





class CLIArgs(ImmutableDict):

    

    def __init__(self, mapping):

        toplevel = {}

        for key, value in mapping.items():

            toplevel[key] = _make_immutable(value)

        super(CLIArgs, self).__init__(toplevel)



    @classmethod

    def from_options(cls, options):

        return cls(vars(options))





class GlobalCLIArgs(CLIArgs, metaclass=_ABCSingleton):

    

    pass





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "binary_type", "text_type", "add_metaclass")

