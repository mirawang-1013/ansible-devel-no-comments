                                                     

                                                                     

                                                   

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import abc

import functools

import types

import typing as t



from ansible import constants as C

from ansible.errors import AnsibleError

from ansible.utils.display import Display

from ansible.utils import display as _display



from ansible.module_utils._internal import _plugin_info



display = Display()



if t.TYPE_CHECKING:

    from . import loader as _t_loader



                                                                      

MODULE_CACHE = {}                                                

PATH_CACHE = {}                                                             

PLUGIN_PATH_CACHE = {}                                                                      





def get_plugin_class(obj):

    if isinstance(obj, str):

        return obj.lower().replace('module', '')

    else:

        return obj.__class__.__name__.lower().replace('module', '')





class _ConfigurablePlugin(t.Protocol):

    



    def get_option(self, option: str, hostvars: dict[str, object] | None = None) -> t.Any: ...





class _AnsiblePluginInfoMixin(_plugin_info.HasPluginInfo):

    

    _original_path: str | None = None

    _load_name: str | None = None

    _redirected_names: list[str] | None = None

    ansible_aliases: list[str] | None = None

    ansible_name: str | None = None



    @property

    def plugin_type(self) -> str:

        return self.__class__.__name__.lower().replace('module', '')





class AnsiblePlugin(_AnsiblePluginInfoMixin, _ConfigurablePlugin, metaclass=abc.ABCMeta):



                          

    _load_name: str



                                        

    allow_extras: bool = False

    _extras_prefix: str | None = None



    def __init__(self):

        self._options = {}

        self._origins = {}

        self._defs = None



    @property

    def extras_prefix(self):

        if not self._extras_prefix:

            self._extras_prefix = self._load_name.split('.')[-1]

        return self._extras_prefix



    def matches_name(self, possible_names):

        possible_fqcns = set()

        for name in possible_names:

            if '.' not in name:

                possible_fqcns.add(f"ansible.builtin.{name}")

            elif name.startswith("ansible.legacy."):

                possible_fqcns.add(name.removeprefix("ansible.legacy."))

            possible_fqcns.add(name)

        return bool(possible_fqcns.intersection(set(self.ansible_aliases)))



    def get_option_and_origin(self, option, hostvars=None):

        if option not in self._options:

            try:

                                                                                                                                

                self._options[option], self._origins[option] = C.config.get_config_value_and_origin(option, plugin_type=self.plugin_type,

                                                                                                    plugin_name=self._load_name, variables=hostvars)

            except AnsibleError as e:

                                                     

                raise KeyError() from e



        return self._options[option], self._origins[option]



    @functools.cached_property

    def __plugin_info(self):

        

        return _plugin_info.get_plugin_info(self)



    def get_option(self, option, hostvars=None):

        if option not in self._options:

                                      

            self.get_option_and_origin(option, hostvars=hostvars)

        return self._options[option]



    def get_options(self, hostvars=None):

        options = {}

        for option in self.option_definitions.keys():

            options[option] = self.get_option(option, hostvars=hostvars)

        return options



    def set_option(self, option, value):

        self._options[option] = C.config.get_config_value(option, plugin_type=self.plugin_type, plugin_name=self._load_name, direct={option: value})

        self._origins[option] = 'Direct'

        _display._report_config_warnings(self.__plugin_info)



    def set_options(self, task_keys=None, var_options=None, direct=None):

        

        self._options, self._origins = C.config.get_plugin_options_and_origins(self.plugin_type, self._load_name, keys=task_keys,

                                                                               variables=var_options, direct=direct)



                                                                                          

                                                                                                                      

        if self.allow_extras and var_options and '_extras' in var_options:

                                                                                                       

                                                                                                       

            self._options['_extras'] = var_options['_extras']

        _display._report_config_warnings(self.__plugin_info)



    def has_option(self, option):

        if not self._options:

            self.set_options()

        return option in self._options



    @property

    def option_definitions(self):

        if (not hasattr(self, "_defs")) or self._defs is None:

            self._defs = C.config.get_configuration_definitions(plugin_type=self.plugin_type, name=self._load_name)

        return self._defs



    def _check_required(self):

                                                           

        pass



    def __repr__(self):

        ansible_name = getattr(self, 'ansible_name', '(unknown)')

        load_name = getattr(self, '_load_name', '(unknown)')

        return f'{type(self).__name__}(plugin_type={self.plugin_type!r}, {ansible_name=!r}, {load_name=!r})'





class AnsibleJinja2Plugin(AnsiblePlugin, metaclass=abc.ABCMeta):

    def __init__(self, function: t.Callable) -> None:

        super(AnsibleJinja2Plugin, self).__init__()

        self._function = function



                                                                                                                            

        self.accept_args_markers = getattr(self._function, 'accept_args_markers', False)

        self.accept_lazy_markers = getattr(self._function, 'accept_lazy_markers', False)



    @property

    @abc.abstractmethod

    def plugin_type(self) -> str:

        ...



    def _no_options(self, *args, **kwargs) -> t.NoReturn:

        raise NotImplementedError()



    has_option = get_option = get_options = option_definitions = set_option = set_options = _no_options



    @property

    def j2_function(self) -> t.Callable:

        return self._function

