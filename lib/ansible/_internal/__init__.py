from __future__ import annotations



import importlib

import typing as t



from ansible.module_utils import _internal

from ansible.module_utils._internal._json import _profiles





def get_controller_serialize_map() -> dict[type, t.Callable]:

    

    from ansible._internal._templating import _lazy_containers

    from ansible.parsing.vault import EncryptedString



    return {

        _lazy_containers._AnsibleLazyTemplateDict: _profiles._JSONSerializationProfile.discard_tags,

        _lazy_containers._AnsibleLazyTemplateList: _profiles._JSONSerializationProfile.discard_tags,

        EncryptedString: str,                                                                                                                                   

    }





def import_controller_module(module_name: str, /) -> t.Any:

    

    return importlib.import_module(module_name)





def experimental[T](obj: T) -> T:

    

    return obj





def setup() -> None:

    





                                                                                                                                                

                                                                                                                                                          

                                                      

_internal.get_controller_serialize_map = get_controller_serialize_map

_internal.import_controller_module = import_controller_module

_internal.is_controller = True

