                                                                 

                                      

                                                                                                          

"""Collection of low-level utility functions."""



from __future__ import annotations





from collections.abc import Hashable, Mapping, MutableMapping, Sequence                                 



from ansible.module_utils._internal import _no_six

from ansible.module_utils.common import warnings as _warnings





class ImmutableDict(Hashable, Mapping):

    

    def __init__(self, *args, **kwargs):

        self._store = dict(*args, **kwargs)



    def __getitem__(self, key):

        return self._store[key]



    def __iter__(self):

        return self._store.__iter__()



    def __len__(self):

        return self._store.__len__()



    def __hash__(self):

        return hash(frozenset(self.items()))



    def __eq__(self, other):

        try:

            if self.__hash__() == hash(other):

                return True

        except TypeError:

            pass



        return False



    def __repr__(self):

        return 'ImmutableDict({0})'.format(repr(self._store))



    def union(self, overriding_mapping):

        

        return ImmutableDict(self._store, **overriding_mapping)



    def difference(self, subtractive_iterable):

        

        remove_keys = frozenset(subtractive_iterable)

        keys = (k for k in self._store.keys() if k not in remove_keys)

        return ImmutableDict((k, self._store[k]) for k in keys)





def is_string(seq):

    

    return isinstance(seq, (str, bytes))





def is_iterable(seq, include_strings=False):

    

    if not include_strings and is_string(seq):

        return False



    try:

        iter(seq)

        return True

    except TypeError:

        return False





def is_sequence(seq, include_strings=False):

    

    if not include_strings and is_string(seq):

        return False



    return isinstance(seq, Sequence)





def count(seq):

    

    _warnings.deprecate(

        msg="The `ansible.module_utils.common.collections.count` function is deprecated.",

        version="2.23",

        help_text="Use `collections.Counter` from the Python standard library instead.",

    )

    if not is_iterable(seq):

        raise Exception('Argument provided  is not an iterable')

    counters = dict()

    for elem in seq:

        counters[elem] = counters.get(elem, 0) + 1

    return counters





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "binary_type", "text_type")

