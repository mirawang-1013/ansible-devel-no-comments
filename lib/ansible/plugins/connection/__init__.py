                                                          

                                                  

                                                

                          

from __future__ import annotations



import collections.abc as c

import fcntl

import os

import shlex

import typing as t



from abc import abstractmethod

from functools import wraps



from ansible import constants as C

from ansible.errors import AnsibleValueOmittedError

from ansible.module_utils.common.text.converters import to_text

from ansible.playbook.play_context import PlayContext

from ansible.plugins import AnsiblePlugin

from ansible.plugins.become import BecomeBase

from ansible.plugins.shell import ShellBase

from ansible.utils.display import Display

from ansible.plugins.loader import connection_loader, get_shell_plugin

from ansible.utils.path import unfrackpath



display = Display()





__all__ = ['ConnectionBase', 'ensure_connect']



BUFSIZE = 65536





class ConnectionKwargs(t.TypedDict):

    task_uuid: str

    ansible_playbook_pid: str

    shell: t.NotRequired[ShellBase]





def ensure_connect[T, **P](

    func: c.Callable[t.Concatenate[ConnectionBase, P], T],

) -> c.Callable[t.Concatenate[ConnectionBase, P], T]:

    @wraps(func)

    def wrapped(self: ConnectionBase, *args: P.args, **kwargs: P.kwargs) -> T:

        if not self._connected:

            self._connect()

        return func(self, *args, **kwargs)

    return wrapped





class ConnectionBase(AnsiblePlugin):

    



    has_pipelining = False

    has_native_async = False             

    always_pipeline_modules = False             

    has_tty = True                                       

                                                                                          

                                                                            

                                  

    module_implementation_preferences = ('',)                         

    allow_executable = True



                                                                      

                                            

    supports_persistence = False

    force_persistence = False



    default_user: str | None = None



    def __init__(

        self,

        play_context: PlayContext,

        *args: t.Any,

        **kwargs: t.Unpack[ConnectionKwargs],

    ) -> None:



        super(ConnectionBase, self).__init__()



                                                                          

        if not hasattr(self, '_play_context'):

                                                                                                    

            self._play_context = play_context

        if not hasattr(self, '_display'):

                                                                                                               

            self._display = display



        self.success_key = None

        self.prompt = None

        self._connected = False

        self._socket_path: str | None = None



                                   

        if not (shell := kwargs.get('shell')):

            shell_type = play_context.shell if play_context.shell else getattr(self, '_shell_type', None)

            shell = get_shell_plugin(shell_type=shell_type, executable=self._play_context.executable)

        self._shell = shell



        self.become: BecomeBase | None = None



    def set_become_plugin(self, plugin: BecomeBase) -> None:

        self.become = plugin



    @property

    def connected(self) -> bool:

        

        return self._connected



    @property

    def socket_path(self) -> str | None:

        

        return self._socket_path



    @staticmethod

    def _split_ssh_args(argstring: str) -> list[str]:

        

                                                                

        return [to_text(x.strip()) for x in shlex.split(argstring) if x.strip()]



    @property

    @abstractmethod

    def transport(self) -> str:

        

        pass



    @abstractmethod

    def _connect[T](self: T) -> T:

        



    @ensure_connect

    @abstractmethod

    def exec_command(self, cmd: str, in_data: bytes | None = None, sudoable: bool = True) -> tuple[int, bytes, bytes]:

        

        pass



    @ensure_connect

    @abstractmethod

    def put_file(self, in_path: str, out_path: str) -> None:

        

        pass



    @ensure_connect

    @abstractmethod

    def fetch_file(self, in_path: str, out_path: str) -> None:

        

        pass



    @abstractmethod

    def close(self) -> None:

        

        pass



    def connection_lock(self) -> None:

        f = self._play_context.connection_lockfd

        display.vvvv('CONNECTION: pid %d waiting for lock on %d' % (os.getpid(), f), host=self._play_context.remote_addr)

        fcntl.lockf(f, fcntl.LOCK_EX)

        display.vvvv('CONNECTION: pid %d acquired lock on %d' % (os.getpid(), f), host=self._play_context.remote_addr)



    def connection_unlock(self) -> None:

        f = self._play_context.connection_lockfd

        fcntl.lockf(f, fcntl.LOCK_UN)

        display.vvvv('CONNECTION: pid %d released lock on %d' % (os.getpid(), f), host=self._play_context.remote_addr)



    def reset(self) -> None:

        display.warning("Reset is not implemented for this connection")



    def update_vars(self, variables: dict[str, t.Any]) -> None:

        

        for varname in C.COMMON_CONNECTION_VARS:

            value = None

            if varname in variables:

                                      

                continue

            elif 'password' in varname or 'passwd' in varname:

                             

                continue

            elif varname == 'ansible_connection':

                             

                value = self._load_name

            elif varname == 'ansible_shell_type' and self._shell:

                                   

                value = self._shell._load_name

            else:

                                                                                                                          

                options = C.config.get_plugin_options_from_var('connection', self._load_name, varname)

                if options:

                    value = self.get_option(options[0])                                                       

                elif 'become' not in varname:

                                                                                                                              

                    for prop, var_list in C.MAGIC_VARIABLE_MAPPING.items():

                        if varname in var_list:

                            try:

                                value = getattr(self._play_context, prop)

                                break

                            except AttributeError:

                                                                    

                                continue



            if value is not None:

                display.debug('Set connection var {0} to {1}'.format(varname, value))

                variables[varname] = value



    def _resolve_option_variables(self, variables, templar):

        

                                         

        var_options = {

            '_extras': {},

        }

        for var_name in C.config.get_plugin_vars('connection', self._load_name):

            if var_name in variables:

                try:

                    var_options[var_name] = templar.template(variables[var_name])

                except AnsibleValueOmittedError:

                    pass



                                            

        if getattr(self, 'allow_extras', False):

            for var_name in variables:

                if var_name.startswith(f'ansible_{self.extras_prefix}_') and var_name not in var_options:

                    try:

                        var_options['_extras'][var_name] = templar.template(variables[var_name])

                    except AnsibleValueOmittedError:

                        pass



        return var_options



    def is_pipelining_enabled(self, wrap_async: bool = False) -> bool:



        is_enabled = False

        if self.has_pipelining and (not self.become or self.become.pipelining):

            try:

                is_enabled = self.get_option('pipelining')

            except KeyError:

                is_enabled = getattr(self._play_context, 'pipelining', False)



                                                                                                                        

        conditions = [

            is_enabled or self.always_pipeline_modules,                                                               

            not C.DEFAULT_KEEP_REMOTE_FILES,                                           

            not wrap_async or self.has_native_async,                                                                                

        ]

        return all(conditions)





class NetworkConnectionBase(ConnectionBase):

    



    force_persistence = True

                                                      

    _remote_is_local = True



    def __init__(

        self,

        play_context: PlayContext,

        *args: t.Any,

        **kwargs: t.Any,

    ) -> None:

        super(NetworkConnectionBase, self).__init__(play_context, *args, **kwargs)

        self._messages: list[tuple[str, str]] = []

        self._conn_closed = False



        self._network_os = self._play_context.network_os



        self._local = connection_loader.get('local', play_context, '/dev/null')

        self._local.set_options()



        self._sub_plugin: dict[str, t.Any] = {}

        self._cached_variables = (None, None, None)



                                                                         

        self._ansible_playbook_pid = kwargs.get('ansible_playbook_pid')

        self._update_connection_state()



    def __getattr__(self, name):

        try:

            return self.__dict__[name]

        except KeyError:

            if not name.startswith('_'):

                plugin = self._sub_plugin.get('obj')

                if plugin:

                    method = getattr(plugin, name, None)

                    if method is not None:

                        return method

            raise AttributeError("'%s' object has no attribute '%s'" % (self.__class__.__name__, name))



    def exec_command(self, cmd: str, in_data: bytes | None = None, sudoable: bool = True) -> tuple[int, bytes, bytes]:

        return self._local.exec_command(cmd, in_data, sudoable)



    def queue_message(self, level: str, message: str) -> None:

        

        self._messages.append((level, message))



    def pop_messages(self) -> list[tuple[str, str]]:

        messages, self._messages = self._messages, []

        return messages



    def put_file(self, in_path: str, out_path: str) -> None:

        

        return self._local.put_file(in_path, out_path)



    def fetch_file(self, in_path: str, out_path: str) -> None:

        

        return self._local.fetch_file(in_path, out_path)



    def reset(self) -> None:

        

        if self._socket_path:

            self.queue_message('vvvv', 'resetting persistent connection for socket_path %s' % self._socket_path)

            self.close()

        self.queue_message('vvvv', 'reset call on connection instance')



    def close(self) -> None:

        self._conn_closed = True

        if self._connected:

            self._connected = False



    def set_options(

        self,

        task_keys: dict[str, t.Any] | None = None,

        var_options: dict[str, t.Any] | None = None,

        direct: dict[str, t.Any] | None = None,

    ) -> None:

        super(NetworkConnectionBase, self).set_options(task_keys=task_keys, var_options=var_options, direct=direct)

        if self.get_option('persistent_log_messages'):

            warning = "Persistent connection logging is enabled for %s. This will log ALL interactions" % self._play_context.remote_addr

            logpath = getattr(C, 'DEFAULT_LOG_PATH')

            if logpath is not None:

                warning += " to %s" % logpath

            self.queue_message('warning', "%s and WILL NOT redact sensitive configuration like passwords. USE WITH CAUTION!" % warning)



        if self._sub_plugin.get('obj') and self._sub_plugin.get('type') != 'external':

            try:

                self._sub_plugin['obj'].set_options(task_keys=task_keys, var_options=var_options, direct=direct)

            except AttributeError:

                pass



    def _update_connection_state(self) -> None:

        

        ssh = connection_loader.get('ssh', class_only=True)

        control_path = ssh._create_control_path(

            self._play_context.remote_addr, self._play_context.port,

            self._play_context.remote_user, self._play_context.connection,

            self._ansible_playbook_pid

        )



        tmp_path = unfrackpath(C.PERSISTENT_CONTROL_PATH_DIR)

        socket_path = unfrackpath(control_path % dict(directory=tmp_path))



        if os.path.exists(socket_path):

            self._connected = True

            self._socket_path = socket_path



    def _log_messages(self, message: str) -> None:

        if self.get_option('persistent_log_messages'):

            self.queue_message('log', message)

