                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import os

import sys

import typing as t



from collections import defaultdict

from collections.abc import Mapping, MutableMapping



from ansible import constants as C

from ansible.module_utils._internal import _deprecator

from ansible.module_utils._internal._datatag import _tags

from ansible.errors import (AnsibleError, AnsibleParserError, AnsibleUndefinedVariable, AnsibleFileNotFound,

                            AnsibleAssertionError, AnsibleValueOmittedError)

from ansible.inventory.host import Host

from ansible.inventory.helpers import sort_groups, get_group_vars

from ansible.inventory.manager import InventoryManager

from ansible.module_utils.datatag import native_type_name

from ansible.parsing.dataloader import DataLoader

from ansible._internal._templating._engine import TemplateEngine

from ansible.plugins.loader import cache_loader

from ansible.utils.display import Display

from ansible.utils.vars import combine_vars, load_extra_vars, load_options_vars

from ansible.vars.clean import namespace_facts, clean_facts

from ansible.vars.hostvars import HostVars

from ansible.vars.plugins import get_vars_from_inventory_sources, get_vars_from_path

from ansible.vars.reserved import warn_if_reserved



if t.TYPE_CHECKING:

    from ansible.playbook import Play

    from ansible.playbook.task import Task



display = Display()



                                                                                  

_DEPRECATE_TOP_LEVEL_FACT_TAG = _tags.Deprecated(

    msg='INJECT_FACTS_AS_VARS default to `True` is deprecated, top-level facts will not be auto injected after the change.',

    version='2.24',

    deprecator=_deprecator.ANSIBLE_CORE_DEPRECATOR,

    help_text='Use `ansible_facts["fact_name"]` (no `ansible_` prefix) instead.',

)

_DEPRECATE_VARS = _tags.Deprecated(

    msg='The internal "vars" dictionary is deprecated.',

    version='2.24',

    deprecator=_deprecator.ANSIBLE_CORE_DEPRECATOR,

    help_text='Use the `vars` and `varnames` lookups instead.',

)





def _deprecate_top_level_fact(value: t.Any) -> t.Any:

    

                                                                                      

    return _DEPRECATE_TOP_LEVEL_FACT_TAG.tag(value)





def preprocess_vars(a):

    



                                                                                                                                          

    if a is None:

        return None

    elif not isinstance(a, list):

        data = [a]

    else:

        data = a



    for item in data:

        if not isinstance(item, MutableMapping):

            raise AnsibleParserError(

                message="Invalid variable file contents.",

                obj=item,

                help_text="Variable files must contain either a dictionary of variables, or a list of dictionaries.",

            )



    return data





class VariableManager:



    _ALLOWED = frozenset(['plugins_by_group', 'groups_plugins_play', 'groups_plugins_inventory', 'groups_inventory',

                          'all_plugins_play', 'all_plugins_inventory', 'all_inventory'])



    _PLAY_HOSTS_DEPRECATED_TAG = _tags.Deprecated(

        msg='The `play_hosts` magic variable is deprecated.',

        version='2.23',

        deprecator=_deprecator.ANSIBLE_CORE_DEPRECATOR,

        help_text='Use `ansible_play_batch` instead.',

    )



    def __init__(self, loader: DataLoader | None = None, inventory: InventoryManager | None = None, version_info: dict[str, str] | None = None) -> None:

        self._nonpersistent_fact_cache: defaultdict[str, dict] = defaultdict(dict)

        self._vars_cache: defaultdict[str, dict] = defaultdict(dict)

        self._inventory = inventory

        self._loader = loader

        self._hostvars: HostVars | None = None



        self._options_vars = load_options_vars(version_info)



                                                                                            

                                                        

        basedir = self._options_vars.get('basedir', False)

        self.safe_basedir = bool(basedir is False or basedir)



                         

        self._extra_vars = load_extra_vars(loader=self._loader)



                         

        try:

            self._fact_cache = cache_loader.get(C.CACHE_PLUGIN)

        except Exception as ex:

                                                 

                                                     

            display.error_as_warning(None, ex)

            self._fact_cache = cache_loader.get('ansible.builtin.memory')                                                  



    @property

    def extra_vars(self):

        return self._extra_vars



    def set_inventory(self, inventory):

        self._inventory = inventory



    def get_vars(

        self,

        play: Play | None = None,

        host: Host | None = None,

        task: Task | None = None,

        include_hostvars: bool = True,

        use_cache: bool = True,

        _hosts: list[str] | None = None,

        _hosts_all: list[str] | None = None,

        stage: str = 'task',

    ) -> dict[str, t.Any]:

        



        display.debug("in VariableManager get_vars()")



        all_vars: dict[str, t.Any] = dict()

        magic_variables = self._get_magic_variables(

            play=play,

            host=host,

            task=task,

            include_hostvars=include_hostvars,

            _hosts=_hosts,

            _hosts_all=_hosts_all,

        )



        def _combine_and_track(data, new_data, source):

                                                                                                    

            if new_data == {}:

                return data



            return combine_vars(data, new_data)



                               

        basedirs = []

        if self.safe_basedir:                                   

            basedirs = [self._loader.get_basedir()]



        if play:

                                                   

            for role in play.roles:

                if role.public:

                    all_vars = _combine_and_track(all_vars, role.get_default_vars(), "role '%s' defaults" % role.name)



        if task:

                          

            if C.PLAYBOOK_VARS_ROOT == 'all':                     

                basedirs = task.get_search_path()

            elif C.PLAYBOOK_VARS_ROOT in ('bottom', 'playbook_dir'):                        

                basedirs = [task.get_search_path()[0]]

            elif C.PLAYBOOK_VARS_ROOT != 'top':

                                                                 

                raise AnsibleError('Unknown playbook vars logic: %s' % C.PLAYBOOK_VARS_ROOT)



                                                                               

                                                                               

                                                                           

                                                                       

            if task._role is not None and (play or task.action in C._ACTION_INCLUDE_ROLE):

                all_vars = _combine_and_track(all_vars, task._role.get_default_vars(dep_chain=task.get_dep_chain()), "role '%s' defaults" % task._role.name)



        if host:

                                                                           

            all_group = self._inventory.groups.get('all')

            host_groups = sort_groups([g for g in host.get_groups() if g.name != 'all'])



                                                          

            def _plugins_inventory(entities):

                

                return get_vars_from_inventory_sources(self._loader, self._inventory._sources, entities, stage)



            def _plugins_play(entities):

                

                data = {}

                for path in basedirs:

                    data = _combine_and_track(data, get_vars_from_path(self._loader, path, entities, stage), "path '%s'" % path)

                return data



                                                                                                                     

            def all_inventory():

                return all_group.get_vars()



            def all_plugins_inventory():

                return _plugins_inventory([all_group])



            def all_plugins_play():

                return _plugins_play([all_group])



            def groups_inventory():

                

                return get_group_vars(host_groups)



            def groups_plugins_inventory():

                

                return _plugins_inventory(host_groups)



            def groups_plugins_play():

                

                return _plugins_play(host_groups)



            def plugins_by_groups():

                

                data = {}

                for group in host_groups:

                    data[group] = _combine_and_track(data[group], _plugins_inventory(group), "inventory group_vars for '%s'" % group)

                    data[group] = _combine_and_track(data[group], _plugins_play(group), "playbook group_vars for '%s'" % group)

                return data



                                                   

                                                              

            for entry in C.VARIABLE_PRECEDENCE:

                if entry in self._ALLOWED:

                    display.debug('Calling %s to load vars for %s' % (entry, host.name))

                    all_vars = _combine_and_track(all_vars, locals()[entry](), "group vars, precedence entry '%s'" % entry)

                else:

                    display.warning('Ignoring unknown variable precedence entry: %s' % (entry))



                                                                                         

            all_vars = _combine_and_track(all_vars, host.get_vars(), "host vars for '%s'" % host)

            all_vars = _combine_and_track(all_vars, _plugins_inventory([host]), "inventory host_vars for '%s'" % host)

            all_vars = _combine_and_track(all_vars, _plugins_play([host]), "playbook host_vars for '%s'" % host)



                                                                    

            try:

                try:

                    facts = self._fact_cache.get(host.name)

                except KeyError:

                    facts = {}



                all_vars |= namespace_facts(facts)



                inject, origin = C.config.get_config_value_and_origin('INJECT_FACTS_AS_VARS')

                                              

                if inject:

                    if origin == 'default':

                        clean_top = {k: _deprecate_top_level_fact(v) for k, v in clean_facts(facts).items()}

                    else:

                        clean_top = clean_facts(facts)

                    all_vars = _combine_and_track(all_vars, clean_top, "facts")

                else:

                                                                   

                    all_vars = _combine_and_track(all_vars, {'ansible_local': facts.get('ansible_local', {})}, "facts")

            except KeyError:

                pass



        if play:

            all_vars = _combine_and_track(all_vars, play.get_vars(), "play vars")



            vars_files = play.get_vars_files()



            for vars_file_item in vars_files:

                                                                                  

                                                                                   

                                                                                

                                                                                       

                                                                                               

                temp_vars = combine_vars(all_vars, self._extra_vars)

                temp_vars = combine_vars(temp_vars, magic_variables)

                templar = TemplateEngine(loader=self._loader, variables=temp_vars)



                                                                         

                                                                             

                                                 

                vars_file_list = vars_file_item

                if not isinstance(vars_file_list, list):

                    vars_file_list = [vars_file_list]



                                                                             

                                                                             

                                                                          

                try:

                    for vars_file in vars_file_list:

                        vars_file = templar.template(vars_file)

                        if not (isinstance(vars_file, str)):

                            raise AnsibleParserError(

                                message=f"Invalid `vars_files` value of type {native_type_name(vars_file)!r}.",

                                obj=vars_file,

                                help_text="A `vars_files` value should either be a string or list of strings.",

                            )

                        try:

                            play_search_stack = play.get_search_path()

                            found_file = self._loader.path_dwim_relative_stack(play_search_stack, 'vars', vars_file)

                            data = preprocess_vars(self._loader.load_from_file(found_file, unsafe=True, cache='vaulted', trusted_as_template=True))

                            if data is not None:

                                for item in data:

                                    all_vars = _combine_and_track(all_vars, item, "play vars_files from '%s'" % vars_file)

                            display.vvv(f"Read `vars_file` {found_file!r}.")

                            break

                        except AnsibleFileNotFound:

                                                            

                            continue

                        except AnsibleParserError:

                            raise

                        except AnsibleUndefinedVariable:

                            raise

                        except Exception as ex:

                            raise AnsibleParserError(f"Error reading `vars_files` file {vars_file!r}.", obj=vars_file) from ex



                except AnsibleUndefinedVariable as ex:

                    if host is not None:

                        try:

                            facts = self._fact_cache.get(host.name)

                        except KeyError:

                            pass

                        else:

                            if facts.get('module_setup') and task is not None:

                                raise AnsibleUndefinedVariable("an undefined variable was found when attempting to template the vars_files item '%s'"

                                                               % vars_file_item, obj=vars_file_item) from ex



                    display.warning("skipping vars_file item due to an undefined variable", obj=vars_file_item)

                    continue



                                                                                                 

            for role in play.roles:

                if role.public:

                    all_vars = _combine_and_track(all_vars, role.get_vars(include_params=False, only_exports=True), "role '%s' exported vars" % role.name)



                                                                           

                                                                          

                                                               

        if task:

            if task._role:

                all_vars = _combine_and_track(all_vars, task._role.get_vars(task.get_dep_chain(), include_params=False, only_exports=False),

                                              "role '%s' all vars" % task._role.name)

            all_vars = _combine_and_track(all_vars, task.get_vars(), "task vars")



                                                                           

                                                        

        if host:

                                               

            all_vars = _combine_and_track(all_vars, self._vars_cache.get(host.get_name(), dict()), "include_vars")

                                       

            all_vars = _combine_and_track(all_vars, self._nonpersistent_fact_cache.get(host.name, dict()), "set_fact")



                                                               

        if task:

                                                                      

                                                                           

                                                                 

            if task._role:

                all_vars = _combine_and_track(all_vars, task._role.get_role_params(task.get_dep_chain()), "role params")

            all_vars = _combine_and_track(all_vars, task.get_include_params(), "include params")



                    

        all_vars = _combine_and_track(all_vars, self._extra_vars, "extra vars")



                                                                              

        warn_if_reserved(all_vars)



                         

        all_vars = _combine_and_track(all_vars, magic_variables, "magic vars")



                                                                       

                                                                        

        if task:

            all_vars['environment'] = task.environment



                          

        if task or play:

            all_vars['vars'] = _DEPRECATE_VARS.tag({})

            for k, v in all_vars.items():

                                                         

                all_vars['vars'][k] = _DEPRECATE_VARS.tag(v)



        display.debug("done with get_vars()")

        return all_vars



    def _facts_gathered_for_host(self, hostname) -> bool:

        try:

            facts = self._fact_cache.get(hostname)

        except KeyError:

            facts = {}



        return bool(facts.get('_ansible_facts_gathered', False))



    def _get_magic_variables(self, play, host, task, include_hostvars, _hosts=None, _hosts_all=None):

        



        variables = {}

        variables['playbook_dir'] = os.path.abspath(self._loader.get_basedir())

        variables['ansible_playbook_python'] = sys.executable

        variables['ansible_config_file'] = C.CONFIG_FILE



        if play:

                                                                                       

            dependency_role_names = list({d.get_name() for r in play.roles for d in r.get_all_dependencies()})

            play_role_names = [r.get_name() for r in play.roles]



                                                                                                      

            variables['ansible_role_names'] = list(set(dependency_role_names + play_role_names))

                                                                                                      

                                                                                   

            variables['ansible_play_role_names'] = play_role_names

                                                                                                               

                                                                                            

            variables['ansible_dependent_role_names'] = dependency_role_names



                                                                                                                  

            variables['role_names'] = variables['ansible_play_role_names']



            variables['ansible_play_name'] = play.get_name()



        if task:

            if task._role:

                variables['role_name'] = task._role.get_name(include_role_fqcn=False)

                variables['role_path'] = task._role._role_path

                variables['role_uuid'] = str(task._role._uuid)

                variables['ansible_collection_name'] = task._role._role_collection

                variables['ansible_role_name'] = task._role.get_name()



        if self._inventory is not None:

            variables['groups'] = self._inventory.get_groups_dict()

            if play:

                                                                                  

                if not _hosts_all:

                    if not play.finalized and TemplateEngine().is_template(play.hosts):

                        pattern = 'all'

                    else:

                        pattern = play.hosts or 'all'



                    _hosts_all = [h.name for h in self._inventory.get_hosts(pattern=pattern, ignore_restrictions=True)]

                if not _hosts:

                    _hosts = [h.name for h in self._inventory.get_hosts()]



                variables['ansible_play_hosts_all'] = _hosts_all[:]

                variables['ansible_play_hosts'] = [x for x in variables['ansible_play_hosts_all'] if x not in play._removed_hosts]

                variables['ansible_play_batch'] = [x for x in _hosts if x not in play._removed_hosts]



                                                                                                     

                variables['play_hosts'] = self._PLAY_HOSTS_DEPRECATED_TAG.tag(variables['ansible_play_batch'])



                          

        for option, option_value in self._options_vars.items():

            variables[option] = option_value



        if self._hostvars is not None and include_hostvars:

            variables['hostvars'] = self._hostvars



        return variables



    def get_delegated_vars_and_hostname(self, templar, task, variables):

        

        delegated_vars = {}

        delegated_host_name = ...                                                             



        if task.delegate_to:

            try:

                delegated_host_name = templar.template(task.delegate_to)

            except AnsibleValueOmittedError:

                pass



                                           

        if delegated_host_name is ...:

            return delegated_vars, None



        if not delegated_host_name:

            raise AnsibleError('Empty hostname produced from delegate_to: "%s"' % task.delegate_to)



        delegated_host = self._inventory.get_host(delegated_host_name)

        if delegated_host is None:

            for h in self._inventory.get_hosts(ignore_limits=True, ignore_restrictions=True):

                                                                                

                                                                           

                if h.address == delegated_host_name:

                    delegated_host = h

                    break

            else:

                delegated_host = Host(name=delegated_host_name)



        delegated_vars['ansible_delegated_vars'] = {

            delegated_host_name: self.get_vars(

                play=task.get_play(),

                host=delegated_host,

                task=task,

                include_hostvars=True,

            )

        }

        delegated_vars['ansible_delegated_vars'][delegated_host_name]['inventory_hostname'] = variables.get('inventory_hostname')



        return delegated_vars, delegated_host_name



    def clear_facts(self, hostname):

        

        try:

            self._fact_cache.delete(hostname)

        except KeyError:

            pass



    def set_host_facts(self, host, facts):

        



        if not isinstance(facts, Mapping):

            raise AnsibleAssertionError("the type of 'facts' to set for host_facts should be a Mapping but is a %s" % type(facts))



        warn_if_reserved(facts)



        try:

            host_cache = self._fact_cache.get(host)

        except KeyError:

                                       

            host_cache = facts

        else:

            if not isinstance(host_cache, MutableMapping):

                raise TypeError('The object retrieved for {0} must be a MutableMapping but was'

                                ' a {1}'.format(host, type(host_cache)))

                                       

            host_cache |= facts



                                                  

        self._fact_cache.set(host, host_cache)



    def set_nonpersistent_facts(self, host, facts):

        



        if not isinstance(facts, Mapping):

            raise AnsibleAssertionError("the type of 'facts' to set for nonpersistent_facts should be a Mapping but is a %s" % type(facts))



        warn_if_reserved(facts)



        try:

            self._nonpersistent_fact_cache[host] |= facts

        except KeyError:

            self._nonpersistent_fact_cache[host] = facts



    def set_host_variable(self, host, varname, value):

        



        warn_if_reserved([varname])



        if host not in self._vars_cache:

            self._vars_cache[host] = dict()



        if varname in self._vars_cache[host] and isinstance(self._vars_cache[host][varname], MutableMapping) and isinstance(value, MutableMapping):

            self._vars_cache[host] = combine_vars(self._vars_cache[host], {varname: value})

        else:

            self._vars_cache[host][varname] = value

