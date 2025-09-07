from __future__ import annotations



import typing as t



from . import _messages





class HasPluginInfo(t.Protocol):

    



    @property

    def ansible_name(self) -> str | None:

        



    @property

    def plugin_type(self) -> str:

        





def get_plugin_info(value: HasPluginInfo) -> _messages.PluginInfo:

    

    return _messages.PluginInfo(

        resolved_name=value.ansible_name,

        type=normalize_plugin_type(value.plugin_type),

    )





def normalize_plugin_type(value: str) -> _messages.PluginType | None:

    

    value = value.lower()



    if value == 'modules':

        value = 'module'



    try:

        return _messages.PluginType(value)

    except ValueError:

        return None

