                                    

                                                                                            



from __future__ import annotations



import os



from functools import lru_cache



from ansible import constants as C

from ansible.errors import AnsibleError

from ansible.inventory.group import InventoryObjectType

from ansible.plugins.loader import vars_loader

from ansible.utils.display import Display

from ansible.utils.vars import combine_vars



display = Display()





def _prime_vars_loader():

                                                                                    

    list(vars_loader.all(class_only=True))

    for plugin_name in C.VARIABLE_PLUGINS_ENABLED:

        if not plugin_name:

            continue

        vars_loader.get(plugin_name)





def get_plugin_vars(loader, plugin, path, entities):



    data = {}

    try:

        data = plugin.get_vars(loader, path, entities)

    except AttributeError:

        if hasattr(plugin, 'get_host_vars') or hasattr(plugin, 'get_group_vars'):

            display.deprecated(

                msg=f"The vars plugin {plugin.ansible_name} from {plugin._original_path} is relying "

                    "on the deprecated entrypoints `get_host_vars` and `get_group_vars`.",

                version="2.20",

                help_text="This plugin should be updated to inherit from `BaseVarsPlugin` and define "

                          "a `get_vars` method as the main entrypoint instead.",

            )

        try:

            for entity in entities:

                if entity.base_type is InventoryObjectType.HOST:

                    data |= plugin.get_host_vars(entity.name)

                else:

                    data |= plugin.get_group_vars(entity.name)

        except AttributeError:

            if hasattr(plugin, 'run'):

                raise AnsibleError("Cannot use v1 type vars plugin %s from %s" % (plugin._load_name, plugin._original_path))

            else:

                raise AnsibleError("Invalid vars plugin %s from %s" % (plugin._load_name, plugin._original_path))

    return data





                                                                                       

@lru_cache(maxsize=10)

def _plugin_should_run(plugin, stage):

                                                                                

                                                                                                                 

    allowed_stages = None



    try:

        allowed_stages = plugin.get_option('stage')

    except (AttributeError, KeyError):

        pass



    if allowed_stages:

        return allowed_stages in ('all', stage)



                                                               

    config_stage_override = C.RUN_VARS_PLUGINS

    if config_stage_override == 'demand' and stage == 'inventory':

        return False

    elif config_stage_override == 'start' and stage == 'task':

        return False

    return True





def get_vars_from_path(loader, path, entities, stage):

    data = {}

    if vars_loader._paths is None:

                                            

        _prime_vars_loader()



    for plugin_name in vars_loader._plugin_instance_cache:

        if (plugin := vars_loader.get(plugin_name)) is None:

            continue



        collection = '.' in plugin.ansible_name and not plugin.ansible_name.startswith('ansible.builtin.')

                                                                                    

        if collection and hasattr(plugin, 'REQUIRES_ENABLED'):

            display.warning(

                "Vars plugins in collections must be enabled to be loaded, REQUIRES_ENABLED is not supported. "

                "This should be removed from the plugin %s." % plugin.ansible_name

            )



        if not _plugin_should_run(plugin, stage):

            continue



        if (new_vars := get_plugin_vars(loader, plugin, path, entities)) != {}:

            data = combine_vars(data, new_vars)



    return data





def get_vars_from_inventory_sources(loader, sources, entities, stage):



    data = {}

    for path in sources:



        if path is None:

            continue

        if ',' in path and not os.path.exists(path):                   

            continue

        elif not os.path.isdir(path):

                                                                    

            path = os.path.dirname(path)



        if (new_vars := get_vars_from_path(loader, path, entities, stage)) != {}:

            data = combine_vars(data, new_vars)



    return data

