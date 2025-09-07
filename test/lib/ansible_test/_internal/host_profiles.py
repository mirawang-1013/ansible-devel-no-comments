



from __future__ import annotations



import abc

import dataclasses

import json

import os

import pathlib

import shlex

import tempfile

import time

import typing as t



from .io import (

    read_text_file,

    write_text_file,

)



from .config import (

    CommonConfig,

    EnvironmentConfig,

    IntegrationConfig,

    TerminateMode,

)



from .host_configs import (

    ControllerConfig,

    ControllerHostConfig,

    DockerConfig,

    HostConfig,

    NetworkInventoryConfig,

    NetworkRemoteConfig,

    OriginConfig,

    PosixConfig,

    PosixRemoteConfig,

    PosixSshConfig,

    PythonConfig,

    RemoteConfig,

    VirtualPythonConfig,

    WindowsInventoryConfig,

    WindowsRemoteConfig,

)



from .core_ci import (

    AnsibleCoreCI,

    SshKey,

    VmResource,

)



from .util import (

    ApplicationError,

    SubprocessError,

    cache,

    display,

    get_type_map,

    sanitize_host_name,

    sorted_versions,

    InternalError,

    HostConnectionError,

    ANSIBLE_TEST_TARGET_ROOT,

    WINDOWS_CONNECTION_VARIABLES,

    ANSIBLE_SOURCE_ROOT,

    ANSIBLE_LIB_ROOT,

    ANSIBLE_TEST_ROOT,

)



from .util_common import (

    get_docs_url,

    intercept_python,

)



from .docker_util import (

    docker_exec,

    docker_image_inspect,

    docker_logs,

    docker_pull,

    docker_rm,

    get_docker_hostname,

    require_docker,

    get_docker_info,

    detect_host_properties,

    run_utility_container,

    SystemdControlGroupV1Status,

    LOGINUID_NOT_SET,

    UTILITY_IMAGE,

)



from .bootstrap import (

    BootstrapDocker,

    BootstrapRemote,

)



from .venv import (

    get_virtual_python,

)



from .ssh import (

    SshConnectionDetail,

    create_ssh_port_forwards,

    SshProcess,

)



from .ansible_util import (

    ansible_environment,

    get_hosts,

    parse_inventory,

)



from .containers import (

    HostType,

    get_container_database,

    run_support_container,

)



from .connections import (

    Connection,

    DockerConnection,

    LocalConnection,

    SshConnection,

)



from .become import (

    Become,

    SUPPORTED_BECOME_METHODS,

    Sudo,

)



from .completion import (

    AuditMode,

    CGroupVersion,

)



from .dev.container_probe import (

    CGroupMount,

    CGroupPath,

    CGroupState,

    MountType,

    check_container_cgroup_status,

)



from .debugging import (

    DebuggerProfile,

    DebuggerSettings,

)





class ControlGroupError(ApplicationError):

    



    def __init__(self, args: CommonConfig, reason: str) -> None:

        engine = require_docker().command

        dd_wsl2 = get_docker_info(args).docker_desktop_wsl2



        message = f'''
{reason}

Run the following commands as root on the container host to resolve this issue:

  mkdir /sys/fs/cgroup/systemd
  mount cgroup -t cgroup /sys/fs/cgroup/systemd -o none,name=systemd,xattr
  chown -R { user} :{ group}  /sys/fs/cgroup/systemd  # only when rootless

NOTE: These changes must be applied each time the container host is rebooted.
'''.strip()



        podman_message = '''
      If rootless Podman is already running [1], you may need to stop it before
      containers are able to use the new mount point.

[1] Check for 'podman' and 'catatonit' processes.
'''



        dd_wsl_message = f'''
      When using Docker Desktop with WSL2, additional configuration [1] is required.

[1] {get_docs_url("https://docs.ansible.com/ansible-core/devel/dev_guide/testing_running_locally.html#docker-desktop-with-wsl2")}
'''



        if engine == 'podman':

            message += podman_message

        elif dd_wsl2:

            message += dd_wsl_message



        message = message.strip()



        super().__init__(message)





@dataclasses.dataclass(frozen=True)

class Inventory:

    



    host_groups: dict[str, dict[str, dict[str, t.Union[str, int]]]]

    extra_groups: t.Optional[dict[str, list[str]]] = None



    @staticmethod

    def create_single_host(name: str, variables: dict[str, t.Union[str, int]]) -> Inventory:

        

        return Inventory(host_groups=dict(all={name: variables}))



    def write(self, args: CommonConfig, path: str) -> None:

        



                                                                                                                                                               

                                                                                                                                                           

                                                                                                                  

                                                                                                                                               



        inventory_text = ''



        for group, hosts in self.host_groups.items():

            inventory_text += f'[{group}]\n'



            for host, variables in hosts.items():

                kvp = ' '.join(f"{key}={value!r}" for key, value in variables.items())

                inventory_text += f'{host} {kvp}\n'



            inventory_text += '\n'



        for group, children in (self.extra_groups or {}).items():

            inventory_text += f'[{group}]\n'



            for child in children:

                inventory_text += f'{child}\n'



            inventory_text += '\n'



        inventory_text = inventory_text.strip()



        if not args.explain:

            write_text_file(path, inventory_text + '\n')



        display.info(f'>>> Inventory\n{inventory_text}', verbosity=3)





class HostProfile[THostConfig: HostConfig](metaclass=abc.ABCMeta):

    



    def __init__(

        self,

        *,

        args: EnvironmentConfig,

        config: THostConfig,

        controller: ControllerHostProfile,

    ) -> None:

        self.args = args

        self.config = config

        self.controller = not controller                                                                               

        self.targets = args.targets if self.controller else []                                                     

        self.controller_profile = controller if isinstance(self, ControllerProfile) else None



        self.state: dict[str, t.Any] = {}

        """State that must be persisted across delegation."""

        self.cache: dict[str, t.Any] = {}

        """Cache that must not be persisted across delegation."""



    @property

    @abc.abstractmethod

    def name(self) -> str:

        



    def pre_provision(self) -> None:

        



    def provision(self) -> None:

        



    def setup(self) -> None:

        



    def on_target_failure(self) -> None:

        



    def deprovision(self) -> None:

        



    def wait(self) -> None:

        



    def configure(self) -> None:

        



    def __getstate__(self):

        return {key: value for key, value in self.__dict__.items() if key not in ('args', 'cache')}



    def __setstate__(self, state):

        self.__dict__.update(state)



                                                                 

        self.cache = {}



    def __str__(self) -> str:

        return f'{self.__class__.__name__}: {self.name}'





class DebuggableProfile[THostConfig: HostConfig](HostProfile[THostConfig], DebuggerProfile, metaclass=abc.ABCMeta):

    



    __DEBUGGING_PORT_KEY = 'debugging_port'

    __DEBUGGING_FORWARDER_KEY = 'debugging_forwarder'



    @property

    def debugger(self) -> DebuggerSettings | None:

        

        return self.args.metadata.debugger_settings



    @property

    def debugging_enabled(self) -> bool:

        

        if self.controller:

            return self.args.metadata.debugger_flags.enable



        return self.args.metadata.debugger_flags.ansiballz



    @property

    def debugger_host(self) -> str:

        

        return 'localhost'



    @property

    def debugger_port(self) -> int:

        

        return self.state.get(self.__DEBUGGING_PORT_KEY) or self.origin_debugger_port



    @property

    def debugging_forwarder(self) -> SshProcess | None:

        

        return self.cache.get(self.__DEBUGGING_FORWARDER_KEY)



    @debugging_forwarder.setter

    def debugging_forwarder(self, value: SshProcess) -> None:

        

        self.cache[self.__DEBUGGING_FORWARDER_KEY] = value



    @property

    def origin_debugger_port(self) -> int:

        

        return self.debugger.port



    def enable_debugger_forwarding(self, ssh: SshConnectionDetail) -> None:

        

        if not self.debugging_enabled:

            return



        endpoint = ('localhost', self.origin_debugger_port)

        forwards = [endpoint]



        self.debugging_forwarder = create_ssh_port_forwards(self.args, ssh, forwards)



        port_forwards = self.debugging_forwarder.collect_port_forwards()



        self.state[self.__DEBUGGING_PORT_KEY] = port = port_forwards[endpoint]



        display.info(f'Remote debugging of {self.name!r} is available on port {port}.', verbosity=1)



    def deprovision(self) -> None:

        

        super().deprovision()



        if not self.debugging_forwarder:

            return                         



        self.debugging_forwarder.terminate()



        display.info(f'Waiting for the {self.name!r} remote debugging SSH port forwarding process to terminate.', verbosity=1)



        self.debugging_forwarder.wait()



    def get_source_mapping(self) -> dict[str, str]:

        

        from . import data_context



        if collection := data_context().content.collection:

            source_mapping = {

                f"{self.args.metadata.ansible_test_root}/": f'{ANSIBLE_TEST_ROOT}/',

                f"{self.args.metadata.ansible_lib_root}/": f'{ANSIBLE_LIB_ROOT}/',

                f'{self.args.metadata.collection_root}/ansible_collections/': f'{collection.root}/ansible_collections/',

            }

        else:

            ansible_source_root = pathlib.Path(self.args.metadata.ansible_lib_root).parent.parent



            source_mapping = {

                f"{ansible_source_root}/": f'{ANSIBLE_SOURCE_ROOT}/',

            }



        source_mapping = {key: value for key, value in source_mapping.items() if key != value}



        return source_mapping



    def activate_debugger(self) -> None:

        

        if not self.args.metadata.loaded or not self.args.metadata.debugger_flags.self:

            return



        display.info('Activating remote debugging of ansible-test.', verbosity=1)



        os.environ.update(self.debugger.get_environment_variables(self))



        self.debugger.activate_debugger(self)



        pass                                                                                                                                       



    def get_ansiballz_inventory_variables(self) -> dict[str, t.Any]:

        

        if not self.args.metadata.debugger_flags.ansiballz:

            return {}



        debug_type = self.debugger.get_debug_type()



        return {

            f"_ansible_ansiballz_{debug_type}_config": json.dumps(self.get_ansiballz_debugger_config()),

        }



    def get_ansiballz_environment_variables(self) -> dict[str, t.Any]:

        

        if not self.args.metadata.debugger_flags.ansiballz:

            return {}



        debug_type = self.debugger.get_debug_type().upper()



        return {

            f"_ANSIBLE_ANSIBALLZ_{debug_type}_CONFIG": json.dumps(self.get_ansiballz_debugger_config()),

        }



    def get_ansiballz_debugger_config(self) -> dict[str, t.Any]:

        

        debugger_config = self.debugger.get_ansiballz_config(self)



        display.info(f'>>> Debugger Config ({self.name} AnsiballZ)\n{json.dumps(debugger_config, indent=4)}', verbosity=3)



        return debugger_config



    def get_ansible_cli_environment_variables(self) -> dict[str, t.Any]:

        

        if not self.args.metadata.debugger_flags.cli:

            return {}



        debugger_config = dict(

            args=self.debugger.get_cli_arguments(self),

            env=self.debugger.get_environment_variables(self),

        )



        display.info(f'>>> Debugger Config ({self.name} Ansible CLI)\n{json.dumps(debugger_config, indent=4)}', verbosity=3)



        return dict(

            ANSIBLE_TEST_DEBUGGER_CONFIG=json.dumps(debugger_config),

        )





class PosixProfile[TPosixConfig: PosixConfig](HostProfile[TPosixConfig], metaclass=abc.ABCMeta):

    



    @property

    def python(self) -> PythonConfig:

        

        python = self.state.get('python')



        if not python:

            python = self.config.python



            if isinstance(python, VirtualPythonConfig):

                python = get_virtual_python(self.args, python)



            self.state['python'] = python



        return python





class ControllerHostProfile[T: ControllerHostConfig](PosixProfile[T], DebuggableProfile[T], metaclass=abc.ABCMeta):

    



    @abc.abstractmethod

    def get_origin_controller_connection(self) -> Connection:

        



    @abc.abstractmethod

    def get_working_directory(self) -> str:

        





class SshTargetHostProfile[THostConfig: HostConfig](HostProfile[THostConfig], metaclass=abc.ABCMeta):

    



    @abc.abstractmethod

    def get_controller_target_connections(self) -> list[SshConnection]:

        





class RemoteProfile[TRemoteConfig: RemoteConfig](SshTargetHostProfile[TRemoteConfig], metaclass=abc.ABCMeta):

    



    @property

    def name(self) -> str:

        

        return self.config.name



    @property

    def core_ci_state(self) -> t.Optional[dict[str, str]]:

        

        return self.state.get('core_ci')



    @core_ci_state.setter

    def core_ci_state(self, value: dict[str, str]) -> None:

        

        self.state['core_ci'] = value



    def pre_provision(self) -> None:

        

        self.core_ci = self.create_core_ci(load=True)

        self.core_ci.start()



        self.core_ci_state = self.core_ci.save()



    def deprovision(self) -> None:

        

        super().deprovision()



        if self.args.remote_terminate == TerminateMode.ALWAYS or (self.args.remote_terminate == TerminateMode.SUCCESS and self.args.success):

            self.delete_instance()



    @property

    def core_ci(self) -> t.Optional[AnsibleCoreCI]:

        

        return self.cache.get('core_ci')



    @core_ci.setter

    def core_ci(self, value: AnsibleCoreCI) -> None:

        

        self.cache['core_ci'] = value



    def get_instance(self) -> t.Optional[AnsibleCoreCI]:

        

        if not self.core_ci and self.core_ci_state:

            self.core_ci = self.create_core_ci(load=False)

            self.core_ci.load(self.core_ci_state)



        return self.core_ci



    def delete_instance(self) -> None:

        

        core_ci = self.get_instance()



        if not core_ci:

            return                                     



        core_ci.stop()



    def wait_for_instance(self) -> AnsibleCoreCI:

        

        core_ci = self.get_instance()

        core_ci.wait()



        return core_ci



    def create_core_ci(self, load: bool) -> AnsibleCoreCI:

        

        if not self.config.arch:

            raise InternalError(f'No arch specified for config: {self.config}')



        return AnsibleCoreCI(

            args=self.args,

            resource=VmResource(

                platform=self.config.platform,

                version=self.config.version,

                architecture=self.config.arch,

                provider=self.config.provider,

                tag='controller' if self.controller else 'target',

            ),

            load=load,

        )





class ControllerProfile(SshTargetHostProfile[ControllerConfig], PosixProfile[ControllerConfig], DebuggableProfile[ControllerConfig]):

    



    @property

    def name(self) -> str:

        

        return self.controller_profile.name



    @property

    def debugger_port(self) -> int:

        

        return self.controller_profile.debugger_port



    def get_controller_target_connections(self) -> list[SshConnection]:

        

        settings = SshConnectionDetail(

            name='localhost',

            host='localhost',

            port=None,

            user='root',

            identity_file=SshKey(self.args).key,

            python_interpreter=self.args.controller_python.path,

        )



        return [SshConnection(self.args, settings)]





class DockerProfile(ControllerHostProfile[DockerConfig], SshTargetHostProfile[DockerConfig], DebuggableProfile[DockerConfig]):

    



    MARKER = 'ansible-test-marker'



    @dataclasses.dataclass(frozen=True)

    class InitConfig:

        



        options: list[str]

        command: str

        command_privileged: bool

        expected_mounts: tuple[CGroupMount, ...]



    @property

    def name(self) -> str:

        

        return self.config.name



    @property

    def container_name(self) -> t.Optional[str]:

        

        return self.state.get('container_name')



    @container_name.setter

    def container_name(self, value: str) -> None:

        

        self.state['container_name'] = value



    @property

    def cgroup_path(self) -> t.Optional[str]:

        

        return self.state.get('cgroup_path')



    @cgroup_path.setter

    def cgroup_path(self, value: str) -> None:

        

        self.state['cgroup_path'] = value



    @property

    def label(self) -> str:

        

        return f'{"controller" if self.controller else "target"}'



    def provision(self) -> None:

        

        init_probe = self.args.dev_probe_cgroups is not None

        init_config = self.get_init_config()



        container = run_support_container(

            args=self.args,

            context='__test_hosts__',

            image=self.config.image,

            name=f'ansible-test-{self.label}',

            ports=[22],

            publish_ports=self.debugging_enabled or not self.controller,                                                                            

            options=init_config.options,

            cleanup=False,

            cmd=self.build_init_command(init_config, init_probe),

        )



        if not container:

            if self.args.prime_containers:

                if init_config.command_privileged or init_probe:

                    docker_pull(self.args, UTILITY_IMAGE)



            return



        self.container_name = container.name



        try:

            options = ['--pid', 'host', '--privileged']



            if init_config.command and init_config.command_privileged:

                init_command = init_config.command



                if not init_probe:

                    init_command += f' && {shlex.join(self.wake_command)}'



                cmd = ['nsenter', '-t', str(container.details.container.pid), '-m', '-p', 'sh', '-c', init_command]

                run_utility_container(self.args, f'ansible-test-init-{self.label}', cmd, options)



            if init_probe:

                check_container_cgroup_status(self.args, self.config, self.container_name, init_config.expected_mounts)



                cmd = ['nsenter', '-t', str(container.details.container.pid), '-m', '-p'] + self.wake_command

                run_utility_container(self.args, f'ansible-test-wake-{self.label}', cmd, options)

        except SubprocessError:

            display.info(f'Checking container "{self.container_name}" logs...')

            docker_logs(self.args, self.container_name)



            raise



    def get_init_config(self) -> InitConfig:

        

        self.check_cgroup_requirements()



        engine = require_docker().command

        init_config = getattr(self, f'get_{engine}_init_config')()



        return init_config



    def get_podman_init_config(self) -> InitConfig:

        

        options = self.get_common_run_options()

        command: t.Optional[str] = None

        command_privileged = False

        expected_mounts: tuple[CGroupMount, ...]



        cgroup_version = get_docker_info(self.args).cgroup_version



                                                                                                                          

                                                                                               

                                                                       

                                                                        

                                                             

        options.extend(('--cap-add', 'SYS_CHROOT'))



                                                                                                                                     

         

                                                                          

         

                                                                                                                                                    

                                                                                      

                                                     

         

                                                                                                                      

                                                                                                                                              

                                                                                                                          

                                                                                                                             

         

                                                                                                                                               

                                                                                                                           

                                                                                              

         

                                                                                                                                                       

                                                                                                                         

        if self.config.audit == AuditMode.REQUIRED and detect_host_properties(self.args).audit_code == 'EPERM':

            options.extend(('--cap-add', 'AUDIT_WRITE'))



                                                                                                                                       

         

                                                                                                  

                                                           

         

                                                                                                                                      

                                                                                                                         

         

                                                                                                                                                     

                                                                                                                 

                                                                                                                                            

                                                                                                                   

                                                                                        

         

                                                                                                           

                                                                                                                                  

                                                                                                                                             

        if (loginuid := detect_host_properties(self.args).loginuid) not in (0, LOGINUID_NOT_SET, None):

            display.warning(f'Running containers with capability AUDIT_CONTROL since the container loginuid ({loginuid}) is incorrect. '

                            'This is most likely due to use of sudo to run ansible-test when loginuid is already set.', unique=True)



            options.extend(('--cap-add', 'AUDIT_CONTROL'))



        if self.config.cgroup == CGroupVersion.NONE:

                                                                        



            options.extend((

                                                                                                                   

                                                                                                                    

                                                                                                         

                                                         

                                                                                

                '--systemd', 'false',

                                                                                      

                '--cgroupns', 'private',

                                                                                                            

                                                                                                                     

                '--tmpfs', '/sys/fs/cgroup',

            ))



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.TMPFS, writable=True, state=None),

            )

        elif self.config.cgroup in (CGroupVersion.V1_V2, CGroupVersion.V1_ONLY) and cgroup_version == 1:

                                                                                                                               

                                                                                              

                                                                                                             

                                                                                           



            options.extend((

                                                                                                                             

                '--systemd', 'always',

                                                                                                                                      

                '--cgroupns', 'host',

                                                                                                                                           

                                                                                   

                '--tmpfs', '/sys/fs/cgroup',

            ))



            self.check_systemd_cgroup_v1(options)          



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.TMPFS, writable=True, state=None),

                                                         

                                                            

                CGroupMount(path=CGroupPath.SYSTEMD, type=MountType.CGROUP_V1, writable=None, state=CGroupState.HOST),

                                                               

                                                            

                CGroupMount(path=CGroupPath.SYSTEMD_RELEASE_AGENT, type=None, writable=False, state=None),

            )

        elif self.config.cgroup in (CGroupVersion.V1_V2, CGroupVersion.V2_ONLY) and cgroup_version == 2:

                                                                                                  



            options.extend((

                                                                                                                             

                '--systemd', 'always',

                                                                                                        

                '--cgroupns', 'private',

            ))



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.CGROUP_V2, writable=True, state=CGroupState.PRIVATE),

            )

        elif self.config.cgroup == CGroupVersion.V1_ONLY and cgroup_version == 2:

                                                                                                                           

                                                                                             

            cgroup_path = self.create_systemd_cgroup_v1()          

            command = f'echo 1 > {cgroup_path}/cgroup.procs'



            options.extend((

                                                                                           

                '--systemd', 'always',

                                                                                                                                              

                                                                                                          

                                                         

                                                                                                                                 

                                                                                                                                                            

                                    

                '--cgroupns', 'private',

                                                                                                                 

                                                                                                               

                                                                                                                                           

                                                                                                           

                                                                                                                     

                                                                    

                                                         

                                                                                                                                 

                                                                                                                                                     

                                                                                                                     

                '--volume', '/sys/fs/cgroup/systemd:/sys/fs/cgroup/systemd:ro',

                                                                                                          

                '--volume', f'{cgroup_path}:{cgroup_path}:rw',

            ))



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.CGROUP_V2, writable=True, state=CGroupState.PRIVATE),

                CGroupMount(path=CGroupPath.SYSTEMD, type=MountType.CGROUP_V1, writable=False, state=CGroupState.SHADOWED),

                CGroupMount(path=cgroup_path, type=MountType.CGROUP_V1, writable=True, state=CGroupState.HOST),

            )

        else:

            raise InternalError(f'Unhandled cgroup configuration: {self.config.cgroup} on cgroup v{cgroup_version}.')



        return self.InitConfig(

            options=options,

            command=command,

            command_privileged=command_privileged,

            expected_mounts=expected_mounts,

        )



    def get_docker_init_config(self) -> InitConfig:

        

        options = self.get_common_run_options()

        command: t.Optional[str] = None

        command_privileged = False

        expected_mounts: tuple[CGroupMount, ...]



        cgroup_version = get_docker_info(self.args).cgroup_version



        if self.config.cgroup == CGroupVersion.NONE:

                                                                        



            if get_docker_info(self.args).cgroupns_option_supported:

                                                                 

                                                                                             

                                                                                                                                      

                                                                                                                         

                                                                                                                                                             

                options.extend((

                                                                                          

                    '--cgroupns', 'private',

                ))



            options.extend((

                                                                                                            

                                                                                                                     

                '--tmpfs', '/sys/fs/cgroup',

            ))



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.TMPFS, writable=True, state=None),

            )

        elif self.config.cgroup in (CGroupVersion.V1_V2, CGroupVersion.V1_ONLY) and cgroup_version == 1:

                                                                                                                              

                                                                                              

                                                                                            



            if get_docker_info(self.args).cgroupns_option_supported:

                                                                 

                                                                                             

                                                                                                                                      

                                                                                                                         

                options.extend((

                                                             

                                                                                                        

                                                                                                 

                                                                                          

                    '--cgroupns', 'host',

                ))



            options.extend((

                                                                                                                                           

                '--tmpfs', '/sys/fs/cgroup',

                                                                                                                         

                                                                                    

                                                                                                                            

                                                                                                         

                                                                                                                                  

                                                                                                                                                         

                '--volume', '/sys/fs/cgroup/systemd:/sys/fs/cgroup/systemd:rw',

            ))



            self.check_systemd_cgroup_v1(options)          



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.TMPFS, writable=True, state=None),

                CGroupMount(path=CGroupPath.SYSTEMD, type=MountType.CGROUP_V1, writable=True, state=CGroupState.HOST),

            )

        elif self.config.cgroup in (CGroupVersion.V1_V2, CGroupVersion.V2_ONLY) and cgroup_version == 2:

                                                                                                 

                                                                    

                                                                                                           

            command = 'mount -o remount,rw /sys/fs/cgroup/'

            command_privileged = True



            options.extend((

                                                                                                        

                                                                                                                                                        

                                                                     

                                                                                          

                '--cgroupns', 'private',

            ))



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.CGROUP_V2, writable=True, state=CGroupState.PRIVATE),

            )

        elif self.config.cgroup == CGroupVersion.V1_ONLY and cgroup_version == 2:

                                                                                                                           

                                                                                             

            cgroup_path = self.create_systemd_cgroup_v1()          

            command = f'echo 1 > {cgroup_path}/cgroup.procs'



            options.extend((

                                                                                                              

                                                                                                    

                '--cgroupns', 'private',

                                                                                                  

                                                                                     

                '--tmpfs', '/sys/fs/cgroup',

                                                                                                  

                                                                                                           

                '--tmpfs', '/sys/fs/cgroup/systemd',

                                                                                                          

                '--volume', f'{cgroup_path}:{cgroup_path}:rw',

            ))



            expected_mounts = (

                CGroupMount(path=CGroupPath.ROOT, type=MountType.TMPFS, writable=True, state=None),

                CGroupMount(path=CGroupPath.SYSTEMD, type=MountType.TMPFS, writable=True, state=None),

                CGroupMount(path=cgroup_path, type=MountType.CGROUP_V1, writable=True, state=CGroupState.HOST),

            )

        else:

            raise InternalError(f'Unhandled cgroup configuration: {self.config.cgroup} on cgroup v{cgroup_version}.')



        return self.InitConfig(

            options=options,

            command=command,

            command_privileged=command_privileged,

            expected_mounts=expected_mounts,

        )



    def build_init_command(self, init_config: InitConfig, sleep: bool) -> t.Optional[list[str]]:

        

        command = ''



        if init_config.command and not init_config.command_privileged:

            command += f'{init_config.command} && '



        if sleep or init_config.command_privileged:

            command += 'env sleep 60 ; '



        if not command:

            return None



        docker_pull(self.args, self.config.image)

        inspect = docker_image_inspect(self.args, self.config.image)



        command += f'exec {shlex.join(inspect.cmd)}'



        return ['sh', '-c', command]



    @property

    def wake_command(self) -> list[str]:

        

        return ['pkill', 'sleep']



    def check_systemd_cgroup_v1(self, options: list[str]) -> None:

        

        probe_script = (read_text_file(os.path.join(ANSIBLE_TEST_TARGET_ROOT, 'setup', 'check_systemd_cgroup_v1.sh'))

                        .replace('@MARKER@', self.MARKER)

                        .replace('@LABEL@', f'{self.label}-{self.args.session_name}'))



        cmd = ['sh']



        try:

            run_utility_container(self.args, f'ansible-test-cgroup-check-{self.label}', cmd, options, data=probe_script)

        except SubprocessError as ex:

            if error := self.extract_error(ex.stderr):

                raise ControlGroupError(self.args, 'Unable to create a v1 cgroup within the systemd hierarchy.\n'

                                                   f'Reason: {error}') from ex                       



            raise



    def create_systemd_cgroup_v1(self) -> str:

        

        self.cgroup_path = f'/sys/fs/cgroup/systemd/ansible-test-{self.label}-{self.args.session_name}'



                                                                                                                     

                                                                         

        options = ['--volume', '/sys/fs/cgroup/systemd:/sys/fs/cgroup/systemd:rw', '--privileged']

        cmd = ['sh', '-c', f'>&2 echo {shlex.quote(self.MARKER)} && mkdir {shlex.quote(self.cgroup_path)}']



        try:

            run_utility_container(self.args, f'ansible-test-cgroup-create-{self.label}', cmd, options)

        except SubprocessError as ex:

            if error := self.extract_error(ex.stderr):

                raise ControlGroupError(self.args, f'Unable to create a v1 cgroup within the systemd hierarchy.\n'

                                                   f'Reason: {error}') from ex                                   



            raise



        return self.cgroup_path



    @property

    def delete_systemd_cgroup_v1_command(self) -> list[str]:

        

        return ['find', self.cgroup_path, '-type', 'd', '-delete']



    def delete_systemd_cgroup_v1(self) -> None:

        

                                                                                                                     

                                                                                                                              

        options = ['--volume', '/sys/fs/cgroup/systemd:/sys/fs/cgroup/systemd:rw', '--privileged']

        cmd = ['sh', '-c', f'>&2 echo {shlex.quote(self.MARKER)} && {shlex.join(self.delete_systemd_cgroup_v1_command)}']



        try:

            run_utility_container(self.args, f'ansible-test-cgroup-delete-{self.label}', cmd, options)

        except SubprocessError as ex:

            if error := self.extract_error(ex.stderr):

                if error.endswith(': No such file or directory'):

                    return



            display.error(str(ex))



    def extract_error(self, value: str) -> t.Optional[str]:

        

        lines = value.strip().splitlines()



        try:

            idx = lines.index(self.MARKER)

        except ValueError:

            return None



        lines = lines[idx + 1:]

        message = '\n'.join(lines)



        return message



    def check_cgroup_requirements(self) -> None:

        

        cgroup_version = get_docker_info(self.args).cgroup_version



        if cgroup_version not in (1, 2):

            raise ApplicationError(f'The container host provides cgroup v{cgroup_version}, but only version v1 and v2 are supported.')



                                                                                                        

                                                                                             

                                                                                                                                 

                                                            

        if self.config.cgroup == CGroupVersion.V2_ONLY and cgroup_version != 2:

            raise ApplicationError(f'Container {self.config.name} requires cgroup v2 but the container host provides cgroup v{cgroup_version}.')



                                                                                                            

                                                                                                      

         

                                                                

                                                    

                                                                                                        

         

                                                                                 

                                                                                                            

         

                                                                         

         

                                        

                                                                                    

                                                                                

         

                                                                                                      

        if self.config.cgroup == CGroupVersion.V1_ONLY or (self.config.cgroup != CGroupVersion.NONE and get_docker_info(self.args).cgroup_version == 1):

            if (cgroup_v1 := detect_host_properties(self.args).cgroup_v1) != SystemdControlGroupV1Status.VALID:

                if self.config.cgroup == CGroupVersion.V1_ONLY:

                    if get_docker_info(self.args).cgroup_version == 2:

                        reason = f'Container {self.config.name} requires cgroup v1, but the container host only provides cgroup v2.'

                    else:

                        reason = f'Container {self.config.name} requires cgroup v1, but the container host does not appear to be running systemd.'

                else:

                    reason = 'The container host provides cgroup v1, but does not appear to be running systemd.'



                reason += f'\n{cgroup_v1.value}'



                raise ControlGroupError(self.args, reason)                                       



    def setup(self) -> None:

        

        bootstrapper = BootstrapDocker(

            controller=self.controller,

            python_interpreters={self.python.version: self.python.path},

            ssh_key=SshKey(self.args),

        )



        setup_sh = bootstrapper.get_script()

        shell = setup_sh.splitlines()[0][2:]



        try:

            docker_exec(self.args, self.container_name, [shell], data=setup_sh, capture=False)

        except SubprocessError:

            display.info(f'Checking container "{self.container_name}" logs...')

            docker_logs(self.args, self.container_name)

            raise



        if self.debugging_enabled:

            self.enable_debugger_forwarding(self.get_ssh_connection_detail(HostType.origin))



    def deprovision(self) -> None:

        

        super().deprovision()



        container_exists = False



        if self.container_name:

            if self.args.docker_terminate == TerminateMode.ALWAYS or (self.args.docker_terminate == TerminateMode.SUCCESS and self.args.success):

                docker_rm(self.args, self.container_name)

            else:

                container_exists = True



        if self.cgroup_path:

            if container_exists:

                display.notice(f'Remember to run `{require_docker().command} rm -f {self.container_name}` when finished testing. '

                               f'Then run `{shlex.join(self.delete_systemd_cgroup_v1_command)}` on the container host.')

            else:

                self.delete_systemd_cgroup_v1()

        elif container_exists:

            display.notice(f'Remember to run `{require_docker().command} rm -f {self.container_name}` when finished testing.')



    def wait(self) -> None:

        

        if not self.controller:

            con = self.get_controller_target_connections()[0]

            last_error = ''



            for dummy in range(1, 10):

                try:

                    con.run(['id'], capture=True)

                except SubprocessError as ex:

                    if 'Permission denied' in ex.message:

                        raise



                    last_error = str(ex)

                    time.sleep(1)

                else:

                    return



            display.info('Checking SSH debug output...')

            display.info(last_error)



            if not self.args.delegate and not self.args.host_path:



                def callback() -> None:

                    

                    self.on_target_failure()                                                                     



            else:

                callback = None



            raise HostConnectionError(f'Timeout waiting for {self.config.name} container {self.container_name}.', callback)



    def get_ssh_connection_detail(self, host_type: str) -> SshConnectionDetail:

        

        containers = get_container_database(self.args)

        access = containers.data[host_type]['__test_hosts__'][self.container_name]



        host = access.host_ip

        port = dict(access.port_map())[22]



        settings = SshConnectionDetail(

            name=self.config.name,

            user='root',

            host=host,

            port=port,

            identity_file=SshKey(self.args).key,

            python_interpreter=self.python.path,

                                                                                                                                

                                                                                                                                              

                                                                                                                  

            enable_rsa_sha1='centos6' in self.config.image,

        )



        return settings



    def get_controller_target_connections(self) -> list[SshConnection]:

        

        return [SshConnection(self.args, self.get_ssh_connection_detail(HostType.control))]



    def get_origin_controller_connection(self) -> DockerConnection:

        

        return DockerConnection(self.args, self.container_name)



    def get_working_directory(self) -> str:

        

        return '/root'



    def on_target_failure(self) -> None:

        

        display.info(f'Checking container "{self.container_name}" logs...')



        try:

            docker_logs(self.args, self.container_name)

        except SubprocessError as ex:

            display.error(str(ex))



        if self.config.cgroup != CGroupVersion.NONE:

                                                                               

            display.info(f'Checking container "{self.container_name}" systemd logs...')



            try:

                docker_exec(self.args, self.container_name, ['journalctl'], capture=False)

            except SubprocessError as ex:

                display.error(str(ex))



        display.error(f'Connection to container "{self.container_name}" failed. See logs and original error above.')



    def get_common_run_options(self) -> list[str]:

        

        options = [

                                                                                            

                                                                                                                                        

                                                                                                                                  

                                                                 

                                                                                                     

                                                                                                                                                     

                                                                                                               

                                                                                

                                                                                                                                                               

            '--tmpfs', '/tmp:exec',

            '--tmpfs', '/run:exec',

            '--tmpfs', '/run/lock',                                                                                                

        ]



        if self.config.privileged:

            options.append('--privileged')



        if self.config.memory:

            options.extend([

                f'--memory={self.config.memory}',

                f'--memory-swap={self.config.memory}',

            ])



        if self.config.seccomp != 'default':

            options.extend(['--security-opt', f'seccomp={self.config.seccomp}'])



        docker_socket = '/var/run/docker.sock'



        if get_docker_hostname() != 'localhost' or os.path.exists(docker_socket):

            options.extend(['--volume', f'{docker_socket}:{docker_socket}'])



        return options





class NetworkInventoryProfile(HostProfile[NetworkInventoryConfig]):

    



    @property

    def name(self) -> str:

        

        return self.config.path





class NetworkRemoteProfile(RemoteProfile[NetworkRemoteConfig]):

    



    def wait(self) -> None:

        

        self.wait_until_ready()



    def get_inventory_variables(self) -> dict[str, t.Optional[t.Union[str, int]]]:

        

        core_ci = self.wait_for_instance()

        connection = core_ci.connection



        variables: dict[str, t.Optional[t.Union[str, int]]] = dict(

            ansible_connection=self.config.connection,

            ansible_pipelining='yes',

            ansible_host=connection.hostname,

            ansible_port=connection.port,

            ansible_user=connection.username,

            ansible_ssh_private_key_file=core_ci.ssh_key.key,

                                                                                                                      

                                                                                                                                   

                                                                                                                                                   

                                                                                                                                                          

                                                                      

                                                                      

            ansible_paramiko_use_rsa_sha2_algorithms='no',

            ansible_network_os=f'{self.config.collection}.{self.config.platform}' if self.config.collection else self.config.platform,

        )



        return variables



    def wait_until_ready(self) -> None:

        

        core_ci = self.wait_for_instance()



        if not isinstance(self.args, IntegrationConfig):

            return                                                               



        inventory = Inventory.create_single_host(sanitize_host_name(self.config.name), self.get_inventory_variables())

        env = ansible_environment(self.args)

        module_name = f'{self.config.collection + "." if self.config.collection else ""}{self.config.platform}_command'



        with tempfile.NamedTemporaryFile() as inventory_file:

            inventory.write(self.args, inventory_file.name)



            cmd = ['ansible', '-m', module_name, '-a', 'commands=?', '-i', inventory_file.name, 'all']



            for dummy in range(1, 90):

                try:

                    intercept_python(self.args, self.args.controller_python, cmd, env, capture=True)

                except SubprocessError as ex:

                    display.warning(str(ex))

                    time.sleep(10)

                else:

                    return



            raise HostConnectionError(f'Timeout waiting for {self.config.name} instance {core_ci.instance_id}.')



    def get_controller_target_connections(self) -> list[SshConnection]:

        

        core_ci = self.wait_for_instance()



        settings = SshConnectionDetail(

            name=core_ci.name,

            host=core_ci.connection.hostname,

            port=core_ci.connection.port,

            user=core_ci.connection.username,

            identity_file=core_ci.ssh_key.key,

                                                                                                                                  

                                                                                                                                               

                                                                                                                                                   

            enable_rsa_sha1=True,

        )



        return [SshConnection(self.args, settings)]





class OriginProfile(ControllerHostProfile[OriginConfig]):

    



    @property

    def name(self) -> str:

        

        return 'origin'



    def get_origin_controller_connection(self) -> LocalConnection:

        

        return LocalConnection(self.args)



    def get_working_directory(self) -> str:

        

        return os.getcwd()





class PosixRemoteProfile(ControllerHostProfile[PosixRemoteConfig], RemoteProfile[PosixRemoteConfig], DebuggableProfile[PosixRemoteConfig]):

    



    def wait(self) -> None:

        

        self.wait_until_ready()



    def setup(self) -> None:

        

        if self.debugging_enabled:

            self.enable_debugger_forwarding(self.get_origin_controller_connection().settings)



    def configure(self) -> None:

        

                                                                                                                                       

        python_interpreters = {self.python.version: self.python.path}

        python_interpreters.update({target.python.version: target.python.path for target in self.targets if isinstance(target, ControllerConfig)})

        python_interpreters = {version: python_interpreters[version] for version in sorted_versions(list(python_interpreters.keys()))}



        core_ci = self.wait_for_instance()

        pwd = self.wait_until_ready()



        display.info(f'Remote working directory: {pwd}', verbosity=1)



        bootstrapper = BootstrapRemote(

            controller=self.controller,

            platform=self.config.platform,

            platform_version=self.config.version,

            python_interpreters=python_interpreters,

            ssh_key=core_ci.ssh_key,

        )



        setup_sh = bootstrapper.get_script()

        shell = setup_sh.splitlines()[0][2:]



        ssh = self.get_origin_controller_connection()

        ssh.run([shell], data=setup_sh, capture=False)



    def get_ssh_connection(self) -> SshConnection:

        

        core_ci = self.wait_for_instance()



        settings = SshConnectionDetail(

            name=core_ci.name,

            user=core_ci.connection.username,

            host=core_ci.connection.hostname,

            port=core_ci.connection.port,

            identity_file=core_ci.ssh_key.key,

            python_interpreter=self.python.path,

        )



        if settings.user == 'root':

            become: t.Optional[Become] = None

        elif self.config.become:

            become = SUPPORTED_BECOME_METHODS[self.config.become]()

        else:

            display.warning(f'Defaulting to "sudo" for platform "{self.config.platform}" become support.', unique=True)

            become = Sudo()



        return SshConnection(self.args, settings, become)



    def wait_until_ready(self) -> str:

        

        core_ci = self.wait_for_instance()



        for dummy in range(1, 90):

            try:

                return self.get_working_directory()

            except SubprocessError as ex:

                                                                 

                                                                                                                                                            

                display.warning(str(ex))

                time.sleep(10)



        raise HostConnectionError(f'Timeout waiting for {self.config.name} instance {core_ci.instance_id}.')



    def get_controller_target_connections(self) -> list[SshConnection]:

        

        return [self.get_ssh_connection()]



    def get_origin_controller_connection(self) -> SshConnection:

        

        return self.get_ssh_connection()



    def get_working_directory(self) -> str:

        

        if not self.pwd:

            ssh = self.get_origin_controller_connection()

            stdout = ssh.run(['pwd'], capture=True)[0]



            if self.args.explain:

                return '/pwd'



            pwd = stdout.strip().splitlines()[-1]



            if not pwd.startswith('/'):

                raise Exception(f'Unexpected current working directory "{pwd}" from "pwd" command output:\n{stdout.strip()}')



            self.pwd = pwd



        return self.pwd



    @property

    def pwd(self) -> t.Optional[str]:

        

        return self.cache.get('pwd')



    @pwd.setter

    def pwd(self, value: str) -> None:

        

        self.cache['pwd'] = value





class PosixSshProfile(SshTargetHostProfile[PosixSshConfig], PosixProfile[PosixSshConfig]):

    



    @property

    def name(self) -> str:

        

        return self.config.host



    def get_controller_target_connections(self) -> list[SshConnection]:

        

        settings = SshConnectionDetail(

            name='target',

            user=self.config.user,

            host=self.config.host,

            port=self.config.port,

            identity_file=SshKey(self.args).key,

            python_interpreter=self.python.path,

        )



        return [SshConnection(self.args, settings)]





class WindowsInventoryProfile(SshTargetHostProfile[WindowsInventoryConfig]):

    



    @property

    def name(self) -> str:

        

        return self.config.path



    def get_controller_target_connections(self) -> list[SshConnection]:

        

        inventory = parse_inventory(self.args, self.config.path)

        hosts = get_hosts(inventory, 'windows')

        identity_file = SshKey(self.args).key



        settings = [SshConnectionDetail(

            name=name,

            host=config['ansible_host'],

            port=22,

            user=config['ansible_user'],

            identity_file=identity_file,

            shell_type='powershell',

        ) for name, config in hosts.items()]



        if settings:

            details = '\n'.join(f'{ssh.name} {ssh.user}@{ssh.host}:{ssh.port}' for ssh in settings)

            display.info(f'Generated SSH connection details from inventory:\n{details}', verbosity=1)



        return [SshConnection(self.args, setting) for setting in settings]





class WindowsRemoteProfile(RemoteProfile[WindowsRemoteConfig]):

    



    def wait(self) -> None:

        

        self.wait_until_ready()



    def get_inventory_variables(self) -> dict[str, t.Optional[t.Union[str, int]]]:

        

        core_ci = self.wait_for_instance()

        connection = core_ci.connection



        variables: dict[str, t.Optional[t.Union[str, int]]] = dict(

            ansible_host=connection.hostname,

                                                                                                                               

            ansible_user=connection.username,

            ansible_ssh_private_key_file=core_ci.ssh_key.key,                                                                    

            ansible_test_connection_password=connection.password,                                                                                   

        )



        variables.update(ansible_connection=self.config.connection.split('+')[0])

        variables.update(WINDOWS_CONNECTION_VARIABLES[self.config.connection])



        if variables.pop('use_password'):

            variables.update(ansible_password=connection.password)



        return variables



    def wait_until_ready(self) -> None:

        

        core_ci = self.wait_for_instance()



        if not isinstance(self.args, IntegrationConfig):

            return                                                               



        inventory = Inventory.create_single_host(sanitize_host_name(self.config.name), self.get_inventory_variables())

        env = ansible_environment(self.args)

        module_name = 'ansible.windows.win_ping'



        with tempfile.NamedTemporaryFile() as inventory_file:

            inventory.write(self.args, inventory_file.name)



            cmd = ['ansible', '-m', module_name, '-i', inventory_file.name, 'all']



            for dummy in range(1, 120):

                try:

                    intercept_python(self.args, self.args.controller_python, cmd, env, capture=True)

                except SubprocessError as ex:

                    display.warning(str(ex))

                    time.sleep(10)

                else:

                    return



        raise HostConnectionError(f'Timeout waiting for {self.config.name} instance {core_ci.instance_id}.')



    def get_controller_target_connections(self) -> list[SshConnection]:

        

        core_ci = self.wait_for_instance()



        settings = SshConnectionDetail(

            name=core_ci.name,

            host=core_ci.connection.hostname,

            port=22,

            user=core_ci.connection.username,

            identity_file=core_ci.ssh_key.key,

            shell_type='powershell',

        )



        return [SshConnection(self.args, settings)]





@cache

def get_config_profile_type_map() -> dict[t.Type[HostConfig], t.Type[HostProfile]]:

    

    return get_type_map(HostProfile, HostConfig)





def create_host_profile(

    args: EnvironmentConfig,

    config: HostConfig,

    controller: ControllerHostProfile | None,

) -> HostProfile:

    

    profile_type = get_config_profile_type_map()[type(config)]

    profile = profile_type(args=args, config=config, controller=controller)

    return profile

