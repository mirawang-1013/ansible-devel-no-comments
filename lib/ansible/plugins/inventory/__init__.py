                         

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                   



from __future__ import annotations



import functools

import hashlib

import os

import string

import typing as t



from collections.abc import Mapping



from ansible import template as _template

from ansible.errors import AnsibleError, AnsibleParserError, AnsibleValueOmittedError

from ansible.inventory.group import to_safe_group_name as original_safe

from ansible.module_utils._internal import _plugin_info

from ansible.parsing.utils.addresses import parse_address

from ansible.parsing.dataloader import DataLoader

from ansible.plugins import AnsiblePlugin, _ConfigurablePlugin

from ansible.plugins.cache import CachePluginAdjudicator

from ansible.module_utils.common.text.converters import to_bytes, to_native

from ansible.utils.display import Display

from ansible.utils.vars import combine_vars, load_extra_vars



if t.TYPE_CHECKING:

    from ansible.inventory.data import InventoryData



display = Display()





                

def to_safe_group_name(name):

                                      

    return original_safe(name, force=True, silent=True)





def detect_range(line=None):

    

    return '[' in line





def expand_hostname_range(line=None):

    

    all_hosts = []

    if line:

                                                                   

                      

                    

                                                                  

                       



                                                       

                                 

                                                                            

                                                     

                                                                                      

                                                       



        (head, nrange, tail) = line.replace('[', '|', 1).replace(']', '|', 1).split('|')

        bounds = nrange.split(":")

        if len(bounds) != 2 and len(bounds) != 3:

            raise AnsibleError("host range must be begin:end or begin:end:step")

        beg = bounds[0]

        end = bounds[1]

        if len(bounds) == 2:

            step = 1

        else:

            step = bounds[2]

        if not beg:

            beg = "0"

        if not end:

            raise AnsibleError("host range must specify end value")

        if beg[0] == '0' and len(beg) > 1:

            rlen = len(beg)                                

            if rlen != len(end):

                raise AnsibleError("host range must specify equal-length begin and end formats")



            def fill(x):

                return str(x).zfill(rlen)                  



        else:

            fill = str



        try:

            i_beg = string.ascii_letters.index(beg)

            i_end = string.ascii_letters.index(end)

            if i_beg > i_end:

                raise AnsibleError("host range must have begin <= end")

            seq = list(string.ascii_letters[i_beg:i_end + 1:int(step)])

        except ValueError:                      

            seq = range(int(beg), int(end) + 1, int(step))



        for rseq in seq:

            hname = ''.join((head, fill(rseq), tail))



            if detect_range(hname):

                all_hosts.extend(expand_hostname_range(hname))

            else:

                all_hosts.append(hname)



        return all_hosts





def get_cache_plugin(plugin_name, **kwargs):

    if not plugin_name:

        raise AnsibleError("A cache plugin must be configured to use inventory caching.")



    try:

        cache = CachePluginAdjudicator(plugin_name, **kwargs)

    except AnsibleError as e:

        if 'fact_caching_connection' in to_native(e):

            raise AnsibleError("error, '%s' inventory cache plugin requires the one of the following to be set "

                               "to a writeable directory path:\nansible.cfg:\n[default]: fact_caching_connection,\n"

                               "[inventory]: cache_connection;\nEnvironment:\nANSIBLE_INVENTORY_CACHE_CONNECTION,\n"

                               "ANSIBLE_CACHE_PLUGIN_CONNECTION." % plugin_name)

        else:

            raise



    if cache._plugin.ansible_name != 'ansible.builtin.memory' and kwargs and not getattr(cache._plugin, '_options', None):

        raise AnsibleError('Unable to use cache plugin {0} for inventory. Cache options were provided but may not reconcile '

                           'correctly unless set via set_options. Refer to the porting guide if the plugin derives user settings '

                           'from ansible.constants.'.format(plugin_name))

    return cache





class _BaseInventoryPlugin(AnsiblePlugin):

    



    TYPE = 'generator'



                                        

                                        

                                        

                    

    _sanitize_group_name = staticmethod(to_safe_group_name)



    def __init__(self) -> None:



        super().__init__()



        self._options = {}

        self.display = display



                                                                              

        self.loader: DataLoader | None = None

        self.inventory: InventoryData | None = None

        self._vars: dict[str, t.Any] | None = None



    trusted_by_default: bool = False

    """Inventory plugins that only source templates from trusted sources can set this True to have trust automatically applied to all templates."""



    @functools.cached_property

    def templar(self) -> _template.Templar:

        return _template.Templar(loader=self.loader)



    def parse(self, inventory: InventoryData, loader: DataLoader, path: str, cache: bool = True) -> None:

        

        self.loader = loader

        self.inventory = inventory

        self._vars = load_extra_vars(loader)



    def verify_file(self, path):

        



        valid = False

        b_path = to_bytes(path, errors='surrogate_or_strict')

        if (os.path.exists(b_path) and os.access(b_path, os.R_OK)):

            valid = True

        else:

            self.display.vvv('Skipping due to inventory source not existing or not being readable by the current user')

        return valid



    def _populate_host_vars(self, hosts, variables, group=None, port=None):

        if not isinstance(variables, Mapping):

            raise AnsibleParserError("Invalid data from file, expected dictionary and got:\n\n%s" % to_native(variables))



        for host in hosts:

            self.inventory.add_host(host, group=group, port=port)

            for k in variables:

                self.inventory.set_variable(host, k, variables[k])



    def _read_config_data(self, path):

        



        try:

                                                                                      

                                                                       

            config = self.loader.load_from_file(path, cache='none', trusted_as_template=True)

        except Exception as e:

            raise AnsibleParserError(to_native(e))



                                                                                                                       

        valid_names = getattr(self, '_redirected_names') or [self.NAME]



        if not config:

                     

            raise AnsibleParserError("%s is empty" % (to_native(path)))

        elif config.get('plugin') not in valid_names:

                                        

            raise AnsibleParserError("Incorrect plugin name in file: %s" % config.get('plugin', 'none found'))

        elif not isinstance(config, Mapping):

                                      

            raise AnsibleParserError('inventory source has invalid structure, it should be a dictionary, got: %s' % type(config))



        self.set_options(direct=config, var_options=self._vars)

        if 'cache' in self._options and self.get_option('cache'):

            cache_option_keys = [('_uri', 'cache_connection'), ('_timeout', 'cache_timeout'), ('_prefix', 'cache_prefix')]

            cache_options = dict((opt[0], self.get_option(opt[1])) for opt in cache_option_keys if self.get_option(opt[1]) is not None)

            self._cache = get_cache_plugin(self.get_option('cache_plugin'), **cache_options)



        return config



    def _consume_options(self, data):

        



        for k in self._options:

            if k in data:

                self._options[k] = data.pop(k)



    def _expand_hostpattern(self, hostpattern):

        

                                                                             

                        



        try:

            (pattern, port) = parse_address(hostpattern, allow_ranges=True)

        except Exception:

                                             

            pattern = hostpattern

            port = None



                                                                              

                                                                            



        if detect_range(pattern):

            hostnames = expand_hostname_range(pattern)

        else:

            hostnames = [pattern]



        return (hostnames, port)





class BaseInventoryPlugin(_BaseInventoryPlugin):

    





class BaseFileInventoryPlugin(_BaseInventoryPlugin):

    



    TYPE = 'storage'



    def __init__(self):



        super(BaseFileInventoryPlugin, self).__init__()





class Cacheable(_plugin_info.HasPluginInfo, _ConfigurablePlugin):

    



    _cache: CachePluginAdjudicator



    @property

    def cache(self) -> CachePluginAdjudicator:

        return self._cache



    def load_cache_plugin(self) -> None:

        plugin_name = self.get_option('cache_plugin')

        cache_option_keys = [('_uri', 'cache_connection'), ('_timeout', 'cache_timeout'), ('_prefix', 'cache_prefix')]

        cache_options = dict((opt[0], self.get_option(opt[1])) for opt in cache_option_keys if self.get_option(opt[1]) is not None)

        self._cache = get_cache_plugin(plugin_name, **cache_options)



    def get_cache_key(self, path: str) -> str:

        return f'{self.ansible_name}_{self._get_cache_prefix(path)}'



    def _get_cache_prefix(self, path: str) -> str:

        

        return 'k' + hashlib.sha256(f'{self.ansible_name}{path}'.encode(), usedforsecurity=False).hexdigest()[:6]



    def clear_cache(self) -> None:

        self._cache.clear()



    def update_cache_if_changed(self) -> None:

        self._cache.update_cache_if_changed()



    def set_cache_plugin(self) -> None:

        self._cache.set_cache()





class Constructable(_BaseInventoryPlugin):

    def _compose(self, template, variables, disable_lookups=...):

        

        if disable_lookups is not ...:

            self.display.deprecated("The disable_lookups arg has no effect.", version="2.23")



        try:

            use_extra = self.get_option('use_extra_vars')

        except Exception:

            use_extra = False



        if use_extra:

            self.templar.available_variables = combine_vars(variables, self._vars)

        else:

            self.templar.available_variables = variables



        return self.templar.evaluate_expression(template)



    def _set_composite_vars(self, compose, variables, host, strict=False):

        

        if compose and isinstance(compose, dict):

            for varname in compose:

                try:

                    composite = self._compose(compose[varname], variables)

                except Exception as e:

                    if strict:

                        raise AnsibleError("Could not set %s for host %s: %s" % (varname, host, to_native(e)))

                    continue

                self.inventory.set_variable(host, varname, composite)



    def _add_host_to_composed_groups(self, groups, variables, host, strict=False, fetch_hostvars=True):

        

                                    

        if groups and isinstance(groups, dict):

            if fetch_hostvars:

                variables = combine_vars(variables, self.inventory.get_host(host).get_vars())

            self.templar.available_variables = variables

            for group_name in groups:

                conditional = groups[group_name]

                group_name = self._sanitize_group_name(group_name)

                try:

                    result = self.templar.evaluate_conditional(conditional)

                except Exception as e:

                    if strict:

                        raise AnsibleParserError("Could not add host %s to group %s: %s" % (host, group_name, to_native(e)))

                    continue



                if result:

                                                             

                    group_name = self.inventory.add_group(group_name)

                                       

                    self.inventory.add_child(group_name, host)



    def _add_host_to_keyed_groups(self, keys, variables, host, strict=False, fetch_hostvars=True):

        

        should_default_value = (None, '')



        if keys and isinstance(keys, list):

            for keyed in keys:

                if keyed and isinstance(keyed, dict):



                    if fetch_hostvars:

                        variables = combine_vars(variables, self.inventory.get_host(host).get_vars())

                    try:

                        key = self._compose(keyed.get('key'), variables)

                    except Exception as e:

                        if strict:

                            raise AnsibleParserError("Could not generate group for host %s from %s entry: %s" % (host, keyed.get('key'), to_native(e)))

                        continue

                    default_value_name = keyed.get('default_value', None)

                    trailing_separator = keyed.get('trailing_separator')

                    if trailing_separator is not None and default_value_name is not None:

                        raise AnsibleParserError("parameters are mutually exclusive for keyed groups: default_value|trailing_separator")



                    use_default = key in should_default_value and default_value_name is not None

                    if key or use_default:

                        prefix = keyed.get('prefix', '')

                        sep = keyed.get('separator', '_')

                        raw_parent_name = keyed.get('parent_group', None)



                        try:

                            raw_parent_name = self.templar.template(raw_parent_name)

                        except AnsibleValueOmittedError:

                            raw_parent_name = None

                        except Exception as ex:

                            if strict:

                                raise AnsibleParserError(f'Could not generate parent group {raw_parent_name!r} for group {key!r}: {ex}') from ex



                            continue



                        new_raw_group_names = []

                        if use_default:

                            new_raw_group_names.append(default_value_name)

                        elif isinstance(key, str):

                            new_raw_group_names.append(key)

                        elif isinstance(key, list):

                            for name in key:

                                                                                                   

                                if name in should_default_value and default_value_name is not None:

                                    new_raw_group_names.append(default_value_name)

                                else:

                                    new_raw_group_names.append(name)

                        elif isinstance(key, Mapping):

                            for (gname, gval) in key.items():

                                bare_name = '%s%s%s' % (gname, sep, gval)

                                if gval in should_default_value:

                                                          

                                    if default_value_name is not None:

                                        bare_name = '%s%s%s' % (gname, sep, default_value_name)

                                    elif trailing_separator is False:

                                        bare_name = gname

                                new_raw_group_names.append(bare_name)

                        else:

                            raise AnsibleParserError("Invalid group name format, expected a string or a list of them or dictionary, got: %s" % type(key))



                        for bare_name in new_raw_group_names:

                            if prefix == '' and self.get_option('leading_separator') is False:

                                sep = ''

                            gname = self._sanitize_group_name('%s%s%s' % (prefix, sep, bare_name))

                            result_gname = self.inventory.add_group(gname)

                            self.inventory.add_host(host, result_gname)



                            if raw_parent_name:

                                parent_name = self._sanitize_group_name(raw_parent_name)

                                self.inventory.add_group(parent_name)

                                self.inventory.add_child(parent_name, result_gname)



                    else:

                                                                                                          

                                                                                      

                        if strict and key not in ([], {}):

                            raise AnsibleParserError("No key or key resulted empty for %s in host %s, invalid entry" % (keyed.get('key'), host))

                else:

                    raise AnsibleParserError("Invalid keyed group entry, it must be a dictionary: %s " % keyed)

