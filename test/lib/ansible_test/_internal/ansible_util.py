



from __future__ import annotations



import json

import os

import shutil

import typing as t



from .constants import (

    ANSIBLE_BIN_SYMLINK_MAP,

    SOFT_RLIMIT_NOFILE,

)



from .util import (

    common_environment,

    ApplicationError,

    ANSIBLE_LIB_ROOT,

    ANSIBLE_TEST_ROOT,

    ANSIBLE_TEST_DATA_ROOT,

    ANSIBLE_ROOT,

    ANSIBLE_SOURCE_ROOT,

    ANSIBLE_TEST_TOOLS_ROOT,

    MODE_FILE_EXECUTE,

    raw_command,

    verified_chmod,

)



from .util_common import (

    create_temp_dir,

    ResultType,

    intercept_python,

    get_injector_path,

)



from .config import (

    IntegrationConfig,

    PosixIntegrationConfig,

    EnvironmentConfig,

    CommonConfig,

)



from .data import (

    data_context,

)



from .python_requirements import (

    install_requirements,

)



from .host_configs import (

    PythonConfig,

)



from .thread import (

    mutex,

)





def parse_inventory(args: EnvironmentConfig, inventory_path: str) -> dict[str, t.Any]:

    

    cmd = ['ansible-inventory', '-i', inventory_path, '--list']

    env = ansible_environment(args)

    inventory = json.loads(intercept_python(args, args.controller_python, cmd, env, capture=True, always=True)[0])

    return inventory





def get_hosts(inventory: dict[str, t.Any], group_name: str) -> dict[str, dict[str, t.Any]]:

    

    hostvars = inventory.get('_meta', {}).get('hostvars', {})

    group = inventory.get(group_name, {})

    host_names = group.get('hosts', [])

    hosts = dict((name, hostvars.get(name, {})) for name in host_names)

    return hosts





def ansible_environment(args: CommonConfig, color: bool = True, ansible_config: t.Optional[str] = None) -> dict[str, str]:

    

    env = common_environment()

    path = env['PATH']



    ansible_bin_path = get_ansible_bin_path(args)



    if not path.startswith(ansible_bin_path + os.path.pathsep):

        path = ansible_bin_path + os.path.pathsep + path



    if not ansible_config:

                                                                          

        ansible_config = args.get_ansible_config()



    if not args.explain and not os.path.exists(ansible_config):

        raise ApplicationError('Configuration not found: %s' % ansible_config)



    ansible = dict(

        ANSIBLE_PYTHON_MODULE_RLIMIT_NOFILE=str(SOFT_RLIMIT_NOFILE),

        ANSIBLE_FORCE_COLOR='%s' % 'true' if args.color and color else 'false',

        ANSIBLE_FORCE_HANDLERS='true',                                                 

        ANSIBLE_HOST_PATTERN_MISMATCH='error',                                                                       

        ANSIBLE_INVENTORY='/dev/null',                                    

        ANSIBLE_DEPRECATION_WARNINGS='false',

        ANSIBLE_HOST_KEY_CHECKING='false',

        ANSIBLE_RETRY_FILES_ENABLED='false',

        ANSIBLE_DISPLAY_TRACEBACK=args.display_traceback,

        ANSIBLE_CONFIG=ansible_config,

        ANSIBLE_LIBRARY='/dev/null',

        ANSIBLE_DEVEL_WARNING='false',                                                

        PYTHONPATH=get_ansible_python_path(args),

        PAGER='/bin/cat',

        PATH=path,

                                                                        

                                                                                                               

                                                                                                                 

        ANSIBLE_WORKER_SHUTDOWN_POLL_COUNT='100',

        ANSIBLE_WORKER_SHUTDOWN_POLL_DELAY='0.1',

                                                                                                                                                        

        ANSIBLE_TEST_ANSIBLE_LIB_ROOT=ANSIBLE_LIB_ROOT,                                 

    )



    if isinstance(args, IntegrationConfig) and args.coverage:

                                                                                                                                

                                                         

                                                                                                            

        ansible.update(

            _ANSIBLE_CONNECTION_PATH=os.path.join(get_injector_path(), 'ansible_connection_cli_stub.py'),

        )



    if isinstance(args, PosixIntegrationConfig):

        ansible.update(

            ANSIBLE_PYTHON_INTERPRETER='/set/ansible_python_interpreter/in/inventory',                                                              

        )



    env.update(ansible)



    if args.debug:

        env.update(

            ANSIBLE_DEBUG='true',

            ANSIBLE_LOG_PATH=os.path.join(ResultType.LOGS.name, 'debug.log'),

        )



    if data_context().content.collection:

        env.update(

            ANSIBLE_COLLECTIONS_PATH=data_context().content.collection.root,

        )



    if data_context().content.is_ansible:

        env.update(configure_plugin_paths(args))



    return env





def configure_plugin_paths(args: CommonConfig) -> dict[str, str]:

    

    if not isinstance(args, IntegrationConfig):

        return {}



    support_path = os.path.join(ANSIBLE_SOURCE_ROOT, 'test', 'support', args.command)



                                                                 

    collection_root = os.path.join(support_path, 'collections')



    env = dict(

        ANSIBLE_COLLECTIONS_PATH=collection_root,

    )



                                                             

    plugin_root = os.path.join(support_path, 'plugins')



    plugin_list = [

        'action',

        'become',

        'cache',

        'callback',

        'cliconf',

        'connection',

        'filter',

        'httpapi',

        'inventory',

        'lookup',

        'netconf',

                                     

        'strategy',

        'terminal',

        'test',

        'vars',

    ]



                                                      

    plugin_map = dict(('%s_plugins' % name, name) for name in plugin_list)



                                                                

    plugin_map.update(

        doc_fragment='doc_fragments',

        library='modules',

        module_utils='module_utils',

    )



    env.update(dict(('ANSIBLE_%s' % key.upper(), os.path.join(plugin_root, value)) for key, value in plugin_map.items()))



                                            

    env = dict((key, value) for key, value in env.items() if os.path.isdir(value))



    return env





@mutex

def get_ansible_bin_path(args: CommonConfig) -> str:

    

    try:

        return get_ansible_bin_path.bin_path                              

    except AttributeError:

        pass



    if ANSIBLE_SOURCE_ROOT:

                                                                                                                             

        bin_path = os.path.join(ANSIBLE_ROOT, 'bin')

    else:

                                                                                       

                                                                                                                                               

                                                                                           

                                                                                 

        bin_path = create_temp_dir(prefix='ansible-test-', suffix='-bin')

        bin_links = {os.path.join(bin_path, name): get_cli_path(path) for name, path in ANSIBLE_BIN_SYMLINK_MAP.items()}



        if not args.explain:

            for dst, src in bin_links.items():

                shutil.copy(src, dst)

                verified_chmod(dst, MODE_FILE_EXECUTE)



    get_ansible_bin_path.bin_path = bin_path                              



    return bin_path





def get_cli_path(path: str) -> str:

    

    path_rewrite = {

        '../lib/ansible/': ANSIBLE_LIB_ROOT,

        '../test/lib/ansible_test/': ANSIBLE_TEST_ROOT,

    }



    for prefix, destination in path_rewrite.items():

        if path.startswith(prefix):

            return os.path.join(destination, path[len(prefix):])



    raise RuntimeError(path)





                            

@mutex

def get_ansible_python_path(args: CommonConfig) -> str:

    

    del args                      



    try:

        return get_ansible_python_path.python_path                              

    except AttributeError:

        pass



    if ANSIBLE_SOURCE_ROOT:

                                                                                                            

        python_path = os.path.dirname(ANSIBLE_LIB_ROOT)

    else:

                                                                                             

                                                                  

                                                                                              

        python_path = create_temp_dir(prefix='ansible-test-')



        os.symlink(ANSIBLE_LIB_ROOT, os.path.join(python_path, 'ansible'))



    get_ansible_python_path.python_path = python_path                              



    return python_path





class CollectionDetail:

    



    def __init__(self) -> None:

        self.version: t.Optional[str] = None





class CollectionDetailError(ApplicationError):

    



    def __init__(self, reason: str) -> None:

        super().__init__('Error collecting collection detail: %s' % reason)

        self.reason = reason





def get_collection_detail(python: PythonConfig) -> CollectionDetail:

    

    collection = data_context().content.collection

    directory = os.path.join(collection.root, collection.directory)



    stdout = raw_command([python.path, os.path.join(ANSIBLE_TEST_TOOLS_ROOT, 'collection_detail.py'), directory], capture=True)[0]

    result = json.loads(stdout)

    error = result.get('error')



    if error:

        raise CollectionDetailError(error)



    version = result.get('version')



    detail = CollectionDetail()

    detail.version = str(version) if version is not None else None



    return detail





def run_playbook(

    args: EnvironmentConfig,

    inventory_path: str,

    playbook: str,

    capture: bool,

    variables: t.Optional[dict[str, t.Any]] = None,

) -> None:

    

    playbook_path = os.path.join(ANSIBLE_TEST_DATA_ROOT, 'playbooks', playbook)

    cmd = ['ansible-playbook', '-i', inventory_path, playbook_path]



    if variables:

        cmd.extend(['-e', json.dumps(variables)])



    if args.verbosity:

        cmd.append('-%s' % ('v' * args.verbosity))



    install_requirements(args, None, args.controller_python, ansible=True)                  

    env = ansible_environment(args)

    intercept_python(args, args.controller_python, cmd, env, capture=capture)

