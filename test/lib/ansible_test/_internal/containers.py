



from __future__ import annotations



import collections.abc as c

import contextlib

import json

import random

import time

import uuid

import threading

import typing as t



from .util import (

    ApplicationError,

    SubprocessError,

    display,

    sanitize_host_name,

)



from .util_common import (

    ExitHandler,

    named_temporary_file,

)



from .config import (

    EnvironmentConfig,

    IntegrationConfig,

    SanityConfig,

    ShellConfig,

    UnitsConfig,

    WindowsIntegrationConfig,

)



from .docker_util import (

    ContainerNotFoundError,

    DockerInspect,

    docker_create,

    docker_exec,

    docker_inspect,

    docker_network_inspect,

    docker_pull,

    docker_rm,

    docker_run,

    docker_start,

    get_docker_container_id,

    get_docker_host_ip,

    get_podman_host_ip,

    get_session_container_name,

    require_docker,

    detect_host_properties,

)



from .ansible_util import (

    run_playbook,

)



from .core_ci import (

    SshKey,

)



from .target import (

    IntegrationTarget,

)



from .ssh import (

    SshConnectionDetail,

    SshProcess,

    create_ssh_port_forwards,

    create_ssh_port_redirects,

    generate_ssh_inventory,

)



from .host_configs import (

    ControllerConfig,

    DockerConfig,

    OriginConfig,

    PosixSshConfig,

    PythonConfig,

    RemoteConfig,

    WindowsInventoryConfig,

)



from .connections import (

    SshConnection,

)



from .thread import (

    mutex,

)



                                                                                       

support_containers: dict[str, ContainerDescriptor] = {}

support_containers_mutex = threading.Lock()





class HostType:

    



    origin = 'origin'

    control = 'control'

    managed = 'managed'





def run_support_container(

    args: EnvironmentConfig,

    context: str,

    image: str,

    name: str,

    ports: list[int],

    aliases: t.Optional[list[str]] = None,

    start: bool = True,

    cleanup: bool = True,

    cmd: t.Optional[list[str]] = None,

    env: t.Optional[dict[str, str]] = None,

    options: t.Optional[list[str]] = None,

    publish_ports: bool = True,

) -> t.Optional[ContainerDescriptor]:

    

    name = get_session_container_name(args, name)



    if args.prime_containers:

        docker_pull(args, image)

        return None



                                                                                

                                                                                        

    SshKey(args)



    aliases = aliases or [sanitize_host_name(name)]



    docker_command = require_docker().command

    current_container_id = get_docker_container_id()



    if docker_command == 'docker':

        if isinstance(args.controller, DockerConfig) and all(isinstance(target, (ControllerConfig, DockerConfig)) for target in args.targets):

            publish_ports = False                                                                            



        if current_container_id:

            publish_ports = False                                                                          



    options = options or []



    if start:

        options.append('-dt')                                                                                            



    if publish_ports:

        for port in ports:

            options.extend(['-p', str(port)])



    if env:

        for key, value in env.items():

            options.extend(['--env', '%s=%s' % (key, value)])



    max_open_files = detect_host_properties(args).max_open_files



    options.extend(['--ulimit', 'nofile=%s' % max_open_files])



    if args.dev_systemd_debug:

        options.extend(('--env', 'SYSTEMD_LOG_LEVEL=debug'))



    display.info('Starting new "%s" container.' % name)

    docker_pull(args, image)

    support_container_id = run_container(args, image, name, options, create_only=not start, cmd=cmd)

    running = start



    descriptor = ContainerDescriptor(

        image,

        context,

        name,

        support_container_id,

        ports,

        aliases,

        publish_ports,

        running,

        cleanup,

        env,

    )



    with support_containers_mutex:

        if name in support_containers:

            raise Exception(f'Container already defined: {name}')



        if not support_containers:

            ExitHandler.register(cleanup_containers, args)



        support_containers[name] = descriptor



    display.info(f'Adding "{name}" to container database.')



    if start:

        descriptor.register(args)



    return descriptor





def run_container(

    args: EnvironmentConfig,

    image: str,

    name: str,

    options: t.Optional[list[str]],

    cmd: t.Optional[list[str]] = None,

    create_only: bool = False,

) -> str:

    

    options = list(options or [])

    cmd = list(cmd or [])



    options.extend(['--name', name])



    network = get_docker_preferred_network_name(args)



    if is_docker_user_defined_network(network):

                                                                  

        options.extend(['--network', network])



    for _iteration in range(1, 3):

        try:

            if create_only:

                stdout = docker_create(args, image, options, cmd)[0]

            else:

                stdout = docker_run(args, image, options, cmd)[0]

        except SubprocessError as ex:

            display.error(ex.message)

            display.warning(f'Failed to run docker image "{image}". Waiting a few seconds before trying again.')

            docker_rm(args, name)                                                              

            time.sleep(3)

        else:

            if args.explain:

                stdout = ''.join(random.choice('0123456789abcdef') for _iteration in range(64))



            return stdout.strip()



    raise ApplicationError(f'Failed to run docker image "{image}".')





def start_container(args: EnvironmentConfig, container_id: str) -> tuple[t.Optional[str], t.Optional[str]]:

    

    options: list[str] = []



    for _iteration in range(1, 3):

        try:

            return docker_start(args, container_id, options)

        except SubprocessError as ex:

            display.error(ex.message)

            display.warning(f'Failed to start docker container "{container_id}". Waiting a few seconds before trying again.')

            time.sleep(3)



    raise ApplicationError(f'Failed to start docker container "{container_id}".')





def get_container_ip_address(args: EnvironmentConfig, container: DockerInspect) -> t.Optional[str]:

    

    if container.networks:

        network_name = get_docker_preferred_network_name(args)



        if not network_name:

                                                        

                                                                                

            network_name = sorted(container.networks.keys()).pop(0)



        ipaddress = container.networks[network_name]['IPAddress']

    else:

        ipaddress = container.network_settings['IPAddress']



    if not ipaddress:

        return None



    return ipaddress





@mutex

def get_docker_preferred_network_name(args: EnvironmentConfig) -> t.Optional[str]:

    

    try:

        return get_docker_preferred_network_name.network                              

    except AttributeError:

        pass



    network = None



    if args.docker_network:

        network = args.docker_network

    else:

        current_container_id = get_docker_container_id()



        if current_container_id:

            try:

                                                                                                                               

                                                                                                                               

                container = docker_inspect(args, current_container_id, always=True)

                network = container.get_network_name()

            except ContainerNotFoundError:

                display.warning('Unable to detect the network for the current container. Use the `--docker-network` option if containers are unreachable.')



                                                                      

                                                                                                                                                

                                                                                       

                                                                                      

                                                                                                                    

    if network is None and require_docker().command == 'podman' and docker_network_inspect(args, 'podman', always=True):

        network = 'podman'



    get_docker_preferred_network_name.network = network                              



    return network





def is_docker_user_defined_network(network: str) -> bool:

    

    return bool(network) and network != 'bridge'





@mutex

def get_container_database(args: EnvironmentConfig) -> ContainerDatabase:

    

    try:

        return get_container_database.database                              

    except AttributeError:

        pass



    if args.containers:

        display.info('Parsing container database.', verbosity=1)

        database = ContainerDatabase.from_dict(json.loads(args.containers))

    else:

        display.info('Creating container database.', verbosity=1)

        database = create_container_database(args)



    display.info('>>> Container Database\n%s' % json.dumps(database.to_dict(), indent=4, sort_keys=True), verbosity=3)



    get_container_database.database = database                              



    return database





class ContainerAccess:

    



    def __init__(self, host_ip: str, names: list[str], ports: t.Optional[list[int]], forwards: t.Optional[dict[int, int]]) -> None:

                            

                                                                                                                                      

                                                                           

              

                                                                               

        self.host_ip = host_ip



                                                                                                                                         

        self.names = names



                                                      

        self.ports = ports



                                                                                                      

        self.forwards = forwards



    def port_map(self) -> list[tuple[int, int]]:

        

        if self.forwards:

            ports = list(self.forwards.items())

        else:

            ports = [(port, port) for port in self.ports]



        return ports



    @staticmethod

    def from_dict(data: dict[str, t.Any]) -> ContainerAccess:

        

        forwards = data.get('forwards')



        if forwards:

            forwards = dict((int(key), value) for key, value in forwards.items())



        return ContainerAccess(

            host_ip=data['host_ip'],

            names=data['names'],

            ports=data.get('ports'),

            forwards=forwards,

        )



    def to_dict(self) -> dict[str, t.Any]:

        

        value: dict[str, t.Any] = dict(

            host_ip=self.host_ip,

            names=self.names,

        )



        if self.ports:

            value.update(ports=self.ports)



        if self.forwards:

            value.update(forwards=self.forwards)



        return value





class ContainerDatabase:

    



    def __init__(self, data: dict[str, dict[str, dict[str, ContainerAccess]]]) -> None:

        self.data = data



    @staticmethod

    def from_dict(data: dict[str, t.Any]) -> ContainerDatabase:

        

        return ContainerDatabase(dict((access_name,

                                       dict((context_name,

                                             dict((container_name, ContainerAccess.from_dict(container))

                                                  for container_name, container in containers.items()))

                                            for context_name, containers in contexts.items()))

                                      for access_name, contexts in data.items()))



    def to_dict(self) -> dict[str, t.Any]:

        

        return dict((access_name,

                     dict((context_name,

                           dict((container_name, container.to_dict())

                                for container_name, container in containers.items()))

                          for context_name, containers in contexts.items()))

                    for access_name, contexts in self.data.items())





def local_ssh(args: EnvironmentConfig, python: PythonConfig) -> SshConnectionDetail:

    

    return SshConnectionDetail('localhost', 'localhost', None, 'root', SshKey(args).key, python.path)





def root_ssh(ssh: SshConnection) -> SshConnectionDetail:

    

    settings = ssh.settings.__dict__.copy()



    if ssh.become:

        settings.update(

            user='root',

        )



    return SshConnectionDetail(**settings)





def create_container_database(args: EnvironmentConfig) -> ContainerDatabase:

    

    origin: dict[str, dict[str, ContainerAccess]] = {}

    control: dict[str, dict[str, ContainerAccess]] = {}

    managed: dict[str, dict[str, ContainerAccess]] = {}



    for name, container in support_containers.items():

        if container.details.published_ports:

            if require_docker().command == 'podman':

                host_ip_func = get_podman_host_ip

            else:

                host_ip_func = get_docker_host_ip

            published_access = ContainerAccess(

                host_ip=host_ip_func(),

                names=container.aliases,

                ports=None,

                forwards=dict((port, published_port) for port, published_port in container.details.published_ports.items()),

            )

        else:

            published_access = None                                                                                    



        if container.details.container_ip:

                                                                                                  

            container_access = ContainerAccess(

                host_ip=container.details.container_ip,

                names=container.aliases,

                ports=container.ports,

                forwards=None,

            )

        elif require_docker().command == 'podman':

                                                                                                    

            container_access = ContainerAccess(

                host_ip=get_podman_host_ip(),

                names=container.aliases,

                ports=None,

                forwards=dict((port, published_port) for port, published_port in container.details.published_ports.items()),

            )

        else:

            container_access = None                                             



        if get_docker_container_id():

            if not container_access:

                raise Exception('Missing IP address for container: %s' % name)



            origin_context = origin.setdefault(container.context, {})

            origin_context[name] = container_access

        elif not published_access:

            pass                                                         

        else:

            origin_context = origin.setdefault(container.context, {})

            origin_context[name] = published_access



        if isinstance(args.controller, RemoteConfig):

            pass                           

        elif '-controller-' in name:

            pass                                                                     

        elif isinstance(args.controller, DockerConfig) or (isinstance(args.controller, OriginConfig) and get_docker_container_id()):

            if container_access:

                control_context = control.setdefault(container.context, {})

                control_context[name] = container_access

            else:

                raise Exception('Missing IP address for container: %s' % name)

        else:

            if not published_access:

                raise Exception('Missing published ports for container: %s' % name)



            control_context = control.setdefault(container.context, {})

            control_context[name] = published_access



        if issubclass(args.target_type, (RemoteConfig, WindowsInventoryConfig, PosixSshConfig)):

            pass                           

        elif '-controller-' in name or '-target-' in name:

            pass                                                                             

        elif issubclass(args.target_type, DockerConfig) or (issubclass(args.target_type, OriginConfig) and get_docker_container_id()):

            if container_access:

                managed_context = managed.setdefault(container.context, {})

                managed_context[name] = container_access

            else:

                raise Exception('Missing IP address for container: %s' % name)

        else:

            if not published_access:

                raise Exception('Missing published ports for container: %s' % name)



            managed_context = managed.setdefault(container.context, {})

            managed_context[name] = published_access



    data = {

        HostType.origin: origin,

        HostType.control: control,

        HostType.managed: managed,

    }



    data = dict((key, value) for key, value in data.items() if value)



    return ContainerDatabase(data)





class SupportContainerContext:

    



    def __init__(self, containers: ContainerDatabase, process: t.Optional[SshProcess]) -> None:

        self.containers = containers

        self.process = process



    def close(self) -> None:

        

        if not self.process:

            return                         



        self.process.terminate()



        display.info('Waiting for the session SSH port forwarding process to terminate.', verbosity=1)



        self.process.wait()





@contextlib.contextmanager

def support_container_context(

    args: EnvironmentConfig,

    ssh: t.Optional[SshConnectionDetail],

) -> c.Iterator[t.Optional[ContainerDatabase]]:

    

    if not isinstance(args, (IntegrationConfig, UnitsConfig, SanityConfig, ShellConfig)):

        yield None                                                                                

        return



    containers = get_container_database(args)



    if not containers.data:

        yield ContainerDatabase({})                                                          

        return



    context = create_support_container_context(args, ssh, containers)



    try:

        yield context.containers

    finally:

        context.close()





def create_support_container_context(

    args: EnvironmentConfig,

    ssh: t.Optional[SshConnectionDetail],

    containers: ContainerDatabase,

) -> SupportContainerContext:

    

    host_type = HostType.control



    revised = ContainerDatabase(containers.data.copy())

    source = revised.data.pop(HostType.origin, None)



    container_map: dict[tuple[str, int], tuple[str, str, int]] = {}



    if host_type not in revised.data:

        if not source:

            raise Exception('Missing origin container details.')



        for context_name, context in source.items():

            for container_name, container in context.items():

                if '-controller-' in container_name:

                    continue                                                                     



                for port, access_port in container.port_map():

                    container_map[(container.host_ip, access_port)] = (context_name, container_name, port)



    if not container_map:

        return SupportContainerContext(revised, None)



    if not ssh:

        raise Exception('The %s host was not pre-configured for container access and SSH forwarding is not available.' % host_type)



    forwards = list(container_map.keys())

    process = create_ssh_port_forwards(args, ssh, forwards)

    result = SupportContainerContext(revised, process)



    try:

        port_forwards = process.collect_port_forwards()

        contexts: dict[str, dict[str, ContainerAccess]] = {}



        for forward, forwarded_port in port_forwards.items():

            access_host, access_port = forward

            context_name, container_name, container_port = container_map[(access_host, access_port)]

            container = source[context_name][container_name]

            context = contexts.setdefault(context_name, {})



            forwarded_container = context.setdefault(container_name, ContainerAccess('127.0.0.1', container.names, None, {}))

            forwarded_container.forwards[container_port] = forwarded_port



            display.info('Container "%s" port %d available at %s:%d is forwarded over SSH as port %d.' % (

                container_name, container_port, access_host, access_port, forwarded_port,

            ), verbosity=1)



        revised.data[host_type] = contexts



        return result

    except Exception:

        result.close()

        raise





class ContainerDescriptor:

    



    def __init__(

        self,

        image: str,

        context: str,

        name: str,

        container_id: str,

        ports: list[int],

        aliases: list[str],

        publish_ports: bool,

        running: bool,

        cleanup: bool,

        env: t.Optional[dict[str, str]],

    ) -> None:

        self.image = image

        self.context = context

        self.name = name

        self.container_id = container_id

        self.ports = ports

        self.aliases = aliases

        self.publish_ports = publish_ports

        self.running = running

        self.cleanup = cleanup

        self.env = env

        self.details: t.Optional[SupportContainer] = None



    def start(self, args: EnvironmentConfig) -> None:

        

        start_container(args, self.name)



        self.register(args)



    def register(self, args: EnvironmentConfig) -> SupportContainer:

        

        if self.details:

            raise Exception('Container already registered: %s' % self.name)



        try:

            container = docker_inspect(args, self.name)

        except ContainerNotFoundError:

            if not args.explain:

                raise



                                                                

            container = DockerInspect(args, dict(

                Id=self.container_id,

                NetworkSettings=dict(

                    IPAddress='127.0.0.1',

                    Ports=dict(('%d/tcp' % port, [dict(HostPort=random.randint(30000, 40000) if self.publish_ports else port)]) for port in self.ports),

                ),

                Config=dict(

                    Env=['%s=%s' % (key, value) for key, value in self.env.items()] if self.env else [],

                ),

            ))



        support_container_ip = get_container_ip_address(args, container)



        if self.publish_ports:

                                                                         

            tcp_ports = dict((port, container.get_tcp_port(port)) for port in self.ports)



            if any(not config or len(set(conf['HostPort'] for conf in config)) != 1 for config in tcp_ports.values()):

                raise ApplicationError('Unexpected `docker inspect` results for published TCP ports:\n%s' % json.dumps(tcp_ports, indent=4, sort_keys=True))



            published_ports = dict((port, int(config[0]['HostPort'])) for port, config in tcp_ports.items())

        else:

            published_ports = {}



        self.details = SupportContainer(

            container,

            support_container_ip,

            published_ports,

        )



        return self.details





class SupportContainer:

    



    def __init__(

        self,

        container: DockerInspect,

        container_ip: str,

        published_ports: dict[int, int],

    ) -> None:

        self.container = container

        self.container_ip = container_ip

        self.published_ports = published_ports





def wait_for_file(

    args: EnvironmentConfig,

    container_name: str,

    path: str,

    sleep: int,

    tries: int,

    check: t.Optional[c.Callable[[str], bool]] = None,

) -> str:

    

    display.info('Waiting for container "%s" to provide file: %s' % (container_name, path))



    for _iteration in range(1, tries):

        if _iteration > 1:

            time.sleep(sleep)



        try:

            stdout = docker_exec(args, container_name, ['dd', 'if=%s' % path], capture=True)[0]

        except SubprocessError:

            continue



        if not check or check(stdout):

            return stdout



    raise ApplicationError('Timeout waiting for container "%s" to provide file: %s' % (container_name, path))





def cleanup_containers(args: EnvironmentConfig) -> None:

    

    for container in support_containers.values():

        if container.cleanup:

            docker_rm(args, container.name)





def create_hosts_entries(context: dict[str, ContainerAccess]) -> list[str]:

    

    entries = []

    unique_id = uuid.uuid4()



    for container in context.values():

                                                             

        if container.forwards:

            host_ip = '127.0.0.1'

        else:

            host_ip = container.host_ip



        entries.append('%s %s # ansible-test %s' % (host_ip, ' '.join(container.names), unique_id))



    return entries





def create_container_hooks(

    args: IntegrationConfig,

    control_connections: list[SshConnectionDetail],

    managed_connections: t.Optional[list[SshConnectionDetail]],

) -> tuple[t.Optional[c.Callable[[IntegrationTarget], None]], t.Optional[c.Callable[[IntegrationTarget], None]]]:

    

    containers = get_container_database(args)



    control_contexts = containers.data.get(HostType.control)



    if control_contexts:

        managed_contexts = containers.data.get(HostType.managed)



        if not managed_contexts:

            managed_contexts = create_managed_contexts(control_contexts)



        control_type = 'posix'



        if isinstance(args, WindowsIntegrationConfig):

            managed_type = 'windows'

        else:

            managed_type = 'posix'



        control_state: dict[str, tuple[list[str], list[SshProcess]]] = {}

        managed_state: dict[str, tuple[list[str], list[SshProcess]]] = {}



        def pre_target(target: IntegrationTarget) -> None:

            

            forward_ssh_ports(args, control_connections, '%s_hosts_prepare.yml' % control_type, control_state, target, HostType.control, control_contexts)

            forward_ssh_ports(args, managed_connections, '%s_hosts_prepare.yml' % managed_type, managed_state, target, HostType.managed, managed_contexts)



        def post_target(target: IntegrationTarget) -> None:

            

            cleanup_ssh_ports(args, control_connections, '%s_hosts_restore.yml' % control_type, control_state, target, HostType.control)

            cleanup_ssh_ports(args, managed_connections, '%s_hosts_restore.yml' % managed_type, managed_state, target, HostType.managed)



    else:

        pre_target, post_target = None, None



    return pre_target, post_target





def create_managed_contexts(control_contexts: dict[str, dict[str, ContainerAccess]]) -> dict[str, dict[str, ContainerAccess]]:

    

    managed_contexts: dict[str, dict[str, ContainerAccess]] = {}



    for context_name, control_context in control_contexts.items():

        managed_context = managed_contexts[context_name] = {}



        for container_name, control_container in control_context.items():

            managed_context[container_name] = ContainerAccess(control_container.host_ip, control_container.names, None, dict(control_container.port_map()))



    return managed_contexts





def forward_ssh_ports(

    args: IntegrationConfig,

    ssh_connections: t.Optional[list[SshConnectionDetail]],

    playbook: str,

    target_state: dict[str, tuple[list[str], list[SshProcess]]],

    target: IntegrationTarget,

    host_type: str,

    contexts: dict[str, dict[str, ContainerAccess]],

) -> None:

    

    if ssh_connections is None:

        return



    test_context = None



    for context_name, context in contexts.items():

        context_alias = 'cloud/%s/' % context_name



        if context_alias in target.aliases:

            test_context = context

            break



    if not test_context:

        return



    if not ssh_connections:

        if args.explain:

            return



        raise Exception('The %s host was not pre-configured for container access and SSH forwarding is not available.' % host_type)



    redirects: list[tuple[int, str, int]] = []

    messages = []



    for container_name, container in test_context.items():

        explain = []



        for container_port, access_port in container.port_map():

            if container.forwards:

                redirects.append((container_port, container.host_ip, access_port))



                explain.append('%d -> %s:%d' % (container_port, container.host_ip, access_port))

            else:

                explain.append('%s:%d' % (container.host_ip, container_port))



        if explain:

            if container.forwards:

                message = 'Port forwards for the "%s" container have been established on the %s host' % (container_name, host_type)

            else:

                message = 'Ports for the "%s" container are available on the %s host as' % (container_name, host_type)



            messages.append('%s:\n%s' % (message, '\n'.join(explain)))



    hosts_entries = create_hosts_entries(test_context)

    inventory = generate_ssh_inventory(ssh_connections)



    with named_temporary_file(args, 'ssh-inventory-', '.json', None, inventory) as inventory_path:             

        run_playbook(args, inventory_path, playbook, capture=False, variables=dict(hosts_entries=hosts_entries))



    ssh_processes: list[SshProcess] = []



    if redirects:

        for ssh in ssh_connections:

            ssh_processes.append(create_ssh_port_redirects(args, ssh, redirects))



    target_state[target.name] = (hosts_entries, ssh_processes)



    for message in messages:

        display.info(message, verbosity=1)





def cleanup_ssh_ports(

    args: IntegrationConfig,

    ssh_connections: list[SshConnectionDetail],

    playbook: str,

    target_state: dict[str, tuple[list[str], list[SshProcess]]],

    target: IntegrationTarget,

    host_type: str,

) -> None:

    

    state = target_state.pop(target.name, None)



    if not state:

        return



    (hosts_entries, ssh_processes) = state



    inventory = generate_ssh_inventory(ssh_connections)



    with named_temporary_file(args, 'ssh-inventory-', '.json', None, inventory) as inventory_path:             

        run_playbook(args, inventory_path, playbook, capture=False, variables=dict(hosts_entries=hosts_entries))



    if ssh_processes:

        for process in ssh_processes:

            process.terminate()



        display.info('Waiting for the %s host SSH port forwarding process(es) to terminate.' % host_type, verbosity=1)



        for process in ssh_processes:

            process.wait()

