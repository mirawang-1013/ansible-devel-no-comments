from __future__ import annotations



import re

import pathlib

import sys

import typing as t



from ansible.module_utils._internal import _stack, _messages, _validation, _plugin_info





def deprecator_from_collection_name(collection_name: str | None) -> _messages.PluginInfo | None:

    

                                                                                                                      



    if not collection_name:

        return None



    _validation.validate_collection_name(collection_name)



    return _messages.PluginInfo(

        resolved_name=collection_name,

        type=None,

    )





def get_best_deprecator(*, deprecator: _messages.PluginInfo | None = None, collection_name: str | None = None) -> _messages.PluginInfo:

    

    _skip_stackwalk = True



    if deprecator and collection_name:

        raise ValueError('Specify only one of `deprecator` or `collection_name`.')



    return deprecator or deprecator_from_collection_name(collection_name) or get_caller_plugin_info() or INDETERMINATE_DEPRECATOR





def get_caller_plugin_info() -> _messages.PluginInfo | None:

    

    _skip_stackwalk = True



    if frame_info := _stack.caller_frame():

        return _path_as_plugininfo(frame_info.filename)



    return None                   





def _path_as_plugininfo(path: str) -> _messages.PluginInfo | None:

    

    return _path_as_core_plugininfo(path) or _path_as_collection_plugininfo(path)





def _path_as_core_plugininfo(path: str) -> _messages.PluginInfo | None:

    

    try:

        relpath = str(pathlib.Path(path).relative_to(_ANSIBLE_MODULE_BASE_PATH))

    except ValueError:

        return None                    



    namespace = 'ansible.builtin'



    if match := re.match(r'plugins/(?P<plugin_type>\w+)/(?P<plugin_name>\w+)', relpath):

        plugin_name = match.group("plugin_name")

        plugin_type = _plugin_info.normalize_plugin_type(match.group("plugin_type"))



        if plugin_type not in _DEPRECATOR_PLUGIN_TYPES:

                                                                                                                  

                                                                                                                                       

                                                                                                                              

                                                                                                                                          

            return ANSIBLE_CORE_DEPRECATOR



        if plugin_name == '__init__':

                                                                                                                                            

            return _messages.PluginInfo(resolved_name=namespace, type=plugin_type)

    elif match := re.match(r'modules/(?P<module_name>\w+)', relpath):

                                                   

        plugin_name = match.group("module_name")

        plugin_type = _messages.PluginType.MODULE

    elif match := re.match(r'legacy/(?P<module_name>\w+)', relpath):

                                                                    

        namespace = 'ansible.legacy'



        plugin_name = match.group("module_name")

        plugin_type = _messages.PluginType.MODULE

    else:

        return ANSIBLE_CORE_DEPRECATOR                                                                                                                   



    name = f'{namespace}.{plugin_name}'



    return _messages.PluginInfo(resolved_name=name, type=plugin_type)





def _path_as_collection_plugininfo(path: str) -> _messages.PluginInfo | None:

    

    if not (match := re.search(r'/ansible_collections/(?P<ns>\w+)/(?P<coll>\w+)/plugins/(?P<plugin_type>\w+)/(?P<plugin_name>\w+)', path)):

        return None



    plugin_type = _plugin_info.normalize_plugin_type(match.group('plugin_type'))



    if plugin_type in _AMBIGUOUS_DEPRECATOR_PLUGIN_TYPES:

                                                                                                                                     

                                                                                                 

                                                                                                                      

        return deprecator_from_collection_name('.'.join((match.group('ns'), match.group('coll'))))



    if plugin_type not in _DEPRECATOR_PLUGIN_TYPES:

                                                                                                              

                                                                                                                                   

                                                                                                                                               

        return INDETERMINATE_DEPRECATOR



    name = '.'.join((match.group('ns'), match.group('coll'), match.group('plugin_name')))



                                                                                                      



    return _messages.PluginInfo(resolved_name=name, type=plugin_type)





_ANSIBLE_MODULE_BASE_PATH: t.Final = pathlib.Path(sys.modules['ansible'].__file__).parent

"""Runtime-detected base path of the `ansible` Python package to distinguish between Ansible-owned and external code."""



ANSIBLE_CORE_DEPRECATOR: t.Final = deprecator_from_collection_name('ansible.builtin')

"""Singleton `PluginInfo` instance for ansible-core callers where the plugin can/should not be identified in messages."""



INDETERMINATE_DEPRECATOR: t.Final = _messages.PluginInfo(resolved_name=None, type=None)

"""Singleton `PluginInfo` instance for indeterminate deprecator."""



_DEPRECATOR_PLUGIN_TYPES: t.Final = frozenset(

    {

        _messages.PluginType.ACTION,

        _messages.PluginType.BECOME,

        _messages.PluginType.CACHE,

        _messages.PluginType.CALLBACK,

        _messages.PluginType.CLICONF,

        _messages.PluginType.CONNECTION,

                                           

                                                         

        _messages.PluginType.HTTPAPI,

        _messages.PluginType.INVENTORY,

        _messages.PluginType.LOOKUP,

        _messages.PluginType.MODULE,                        

        _messages.PluginType.NETCONF,

        _messages.PluginType.SHELL,

        _messages.PluginType.STRATEGY,

        _messages.PluginType.TERMINAL,

                                                       

        _messages.PluginType.VARS,

    }

)

"""Plugin types which are valid for identifying a deprecator for deprecation purposes."""



_AMBIGUOUS_DEPRECATOR_PLUGIN_TYPES: t.Final = frozenset(

    {

        _messages.PluginType.FILTER,

        _messages.PluginType.TEST,

    }

)

"""Plugin types for which basename cannot be used to identify the plugin name."""

