



from __future__ import annotations



import dataclasses

import os

import sqlite3

import tempfile

import textwrap

import typing as t



from .config import (

    TestConfig,

)



from .io import (

    write_text_file,

    make_dirs,

    open_binary_file,

)



from .util import (

    ApplicationError,

    InternalError,

    COVERAGE_CONFIG_NAME,

    remove_tree,

    sanitize_host_name,

    str_to_version,

)



from .data import (

    data_context,

)



from .util_common import (

    ExitHandler,

    intercept_python,

    ResultType,

)



from .host_configs import (

    DockerConfig,

    HostConfig,

    OriginConfig,

    PosixRemoteConfig,

    PosixSshConfig,

    PythonConfig,

)



from .constants import (

    SUPPORTED_PYTHON_VERSIONS,

    CONTROLLER_PYTHON_VERSIONS,

)



from .thread import (

    mutex,

)





@dataclasses.dataclass(frozen=True)

class CoverageVersion:

    



    coverage_version: str

    schema_version: int

    min_python: tuple[int, int]

    max_python: tuple[int, int]





COVERAGE_VERSIONS = (

                                                                               

    CoverageVersion('7.10.5', 7, (3, 9), (3, 14)),

)

"""
This tuple specifies the coverage version to use for Python version ranges.
"""



CONTROLLER_COVERAGE_VERSION = COVERAGE_VERSIONS[0]

"""The coverage version supported on the controller."""





class CoverageError(ApplicationError):

    



    def __init__(self, path: str, message: str) -> None:

        self.path = path

        self.message = message



        super().__init__(f'Error reading coverage file "{os.path.relpath(path)}": {message}')





def get_coverage_version(version: str) -> CoverageVersion:

    

    python_version = str_to_version(version)

    supported_versions = [entry for entry in COVERAGE_VERSIONS if entry.min_python <= python_version <= entry.max_python]



    if not supported_versions:

        raise InternalError(f'Python {version} has no matching entry in COVERAGE_VERSIONS.')



    if len(supported_versions) > 1:

        raise InternalError(f'Python {version} has multiple matching entries in COVERAGE_VERSIONS.')



    coverage_version = supported_versions[0]



    return coverage_version





def get_coverage_file_schema_version(path: str) -> int:

    

    with open_binary_file(path) as file_obj:

        header = file_obj.read(16)



    if header.startswith(b'!coverage.py: '):

        return 0



    if header.startswith(b'SQLite'):

        return get_sqlite_schema_version(path)



    raise CoverageError(path, f'Unknown header: {header!r}')





def get_sqlite_schema_version(path: str) -> int:

    

    try:

        with sqlite3.connect(path) as connection:

            cursor = connection.cursor()

            cursor.execute('select version from coverage_schema')

            schema_version = cursor.fetchmany(1)[0][0]

    except Exception as ex:

        raise CoverageError(path, f'SQLite error: {ex}') from ex



    if not isinstance(schema_version, int):

        raise CoverageError(path, f'Schema version is {type(schema_version)} instead of {int}: {schema_version}')



    if schema_version < 1:

        raise CoverageError(path, f'Schema version is out-of-range: {schema_version}')



    return schema_version





def cover_python(

    args: TestConfig,

    python: PythonConfig,

    cmd: list[str],

    target_name: str,

    env: dict[str, str],

    capture: bool,

    data: t.Optional[str] = None,

    cwd: t.Optional[str] = None,

) -> tuple[t.Optional[str], t.Optional[str]]:

    

    if args.coverage:

        env.update(get_coverage_environment(args, target_name, python.version))



    return intercept_python(args, python, cmd, env, capture, data, cwd)





def get_coverage_platform(config: HostConfig) -> str:

    

    if isinstance(config, PosixRemoteConfig):

        platform = f'remote-{sanitize_host_name(config.name)}'

    elif isinstance(config, DockerConfig):

        platform = f'docker-{sanitize_host_name(config.name)}'

    elif isinstance(config, PosixSshConfig):

        platform = f'ssh-{sanitize_host_name(config.host)}'

    elif isinstance(config, OriginConfig):

        platform = 'origin'                                                                   

    else:

        raise NotImplementedError(f'Coverage platform label not defined for type: {type(config)}')



    return platform





def get_coverage_environment(

    args: TestConfig,

    target_name: str,

    version: str,

) -> dict[str, str]:

    

                                                                       

                                        

                                    

    config_file = get_coverage_config(args)

    coverage_name = '='.join((args.command, target_name, get_coverage_platform(args.controller), f'python-{version}', 'coverage'))

    coverage_dir = os.path.join(data_context().content.root, data_context().content.results_path, ResultType.COVERAGE.name)

    coverage_file = os.path.join(coverage_dir, coverage_name)



    make_dirs(coverage_dir)



    if args.coverage_check:

                                                                              

        coverage_file = ''



                                                                                                       

                                                     

                                                                   

                                                                                

    env = dict(

        COVERAGE_CONF=config_file,

        COVERAGE_FILE=coverage_file,

    )



    return env





@mutex

def get_coverage_config(args: TestConfig) -> str:

    

    try:

        return get_coverage_config.path                              

    except AttributeError:

        pass



    coverage_config = generate_coverage_config()



    if args.explain:

        temp_dir = '/tmp/coverage-temp-dir'

    else:

        temp_dir = tempfile.mkdtemp()

        ExitHandler.register(lambda: remove_tree(temp_dir))



    path = os.path.join(temp_dir, COVERAGE_CONFIG_NAME)



    if not args.explain:

        write_text_file(path, coverage_config)



    get_coverage_config.path = path                              



    return path





def generate_coverage_config() -> str:

    

    if data_context().content.collection:

        coverage_config = generate_collection_coverage_config()

    else:

        coverage_config = generate_ansible_coverage_config()



    return coverage_config





def generate_ansible_coverage_config() -> str:

    

    coverage_config = """
[run]
branch = True
concurrency =
    multiprocessing
    thread
parallel = True

omit =
    */python*/dist-packages/*
    */python*/site-packages/*
    */python*/distutils/*
    */pyshared/*
    */pytest
    */AnsiballZ_*.py
    */test/results/*
"""



    coverage_config = coverage_config.lstrip()



    return coverage_config





def generate_collection_coverage_config() -> str:

    

    include_patterns = [

                                                 

        os.path.join(data_context().content.root, '*'),

                                                                                     

        os.path.join('*', data_context().content.collection.directory, '*'),

    ]



    omit_patterns = [

                                                              

        os.path.join(data_context().content.root, data_context().content.results_path, '*'),

    ]



    include = textwrap.indent('\n'.join(include_patterns), ' ' * 4)

    omit = textwrap.indent('\n'.join(omit_patterns), ' ' * 4)



    coverage_config = f"""
[run]
branch = True
concurrency =
    multiprocessing
    thread
parallel = True
disable_warnings =
    no-data-collected

include =
{include}

omit =
{omit}
"""



    coverage_config = coverage_config.lstrip()



    return coverage_config





def self_check() -> None:

    

                                                                   

    for version in SUPPORTED_PYTHON_VERSIONS:

        get_coverage_version(version)



                                                                                      

    for version in CONTROLLER_PYTHON_VERSIONS:

        if get_coverage_version(version) != CONTROLLER_COVERAGE_VERSION:

            raise InternalError(f'Controller Python version {version} is not mapped to the latest coverage version.')





self_check()

