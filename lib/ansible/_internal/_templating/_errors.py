from __future__ import annotations



from ansible.errors import AnsibleTemplatePluginError





class AnsibleTemplatePluginRuntimeError(AnsibleTemplatePluginError):

    



    def __init__(self, plugin_type: str, plugin_name: str) -> None:

        super().__init__(f'The {plugin_type} plugin {plugin_name!r} failed.')





class AnsibleTemplatePluginLoadError(AnsibleTemplatePluginError):

    



    def __init__(self, plugin_type: str, plugin_name: str) -> None:

        super().__init__(f'The {plugin_type} plugin {plugin_name!r} failed to load.')





class AnsibleTemplatePluginNotFoundError(AnsibleTemplatePluginError, KeyError):

    



    def __init__(self, plugin_type: str, plugin_name: str) -> None:

        super().__init__(f'The {plugin_type} plugin {plugin_name!r} was not found.')

