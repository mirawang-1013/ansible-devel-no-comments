



from __future__ import annotations



                                       



import resource



                                                                                                                            

                                                                                                                                                   

SOFT_RLIMIT_NOFILE = 1024



CURRENT_RLIMIT_NOFILE = resource.getrlimit(resource.RLIMIT_NOFILE)

DESIRED_RLIMIT_NOFILE = (SOFT_RLIMIT_NOFILE, CURRENT_RLIMIT_NOFILE[1])



if DESIRED_RLIMIT_NOFILE < CURRENT_RLIMIT_NOFILE:

    resource.setrlimit(resource.RLIMIT_NOFILE, DESIRED_RLIMIT_NOFILE)

    CURRENT_RLIMIT_NOFILE = DESIRED_RLIMIT_NOFILE



import base64

import contextlib

import io

import json

import os

import shlex

import shutil

import subprocess

import sys

import tempfile

import typing as t

import urllib.request



ENCODING = 'utf-8'



Text = type(u'')



VERBOSITY = 0

CONSOLE = sys.stderr





def main():                    

    

    global VERBOSITY                                    



    payload = json.loads(to_text(base64.b64decode(PAYLOAD)))



    VERBOSITY = payload['verbosity']



    script = payload['script']

    commands = payload['commands']



    with tempfile.NamedTemporaryFile(prefix='ansible-test-', suffix='-pip.py') as pip:

        pip.write(to_bytes(script))

        pip.flush()



        for name, options in commands:

            try:

                globals()[name](pip.name, options)

            except ApplicationError as ex:

                print(ex)

                sys.exit(1)





                            

def bootstrap(pip: str, options: dict[str, t.Any]) -> None:

    

    pip_version = options['pip_version']

    packages = options['packages']

    setuptools = options['setuptools']

    wheel = options['wheel']



    del options



    url = 'https://ci-files.testing.ansible.com/ansible-test/get-pip-%s.py' % pip_version

    cache_path = os.path.expanduser('~/.ansible/test/cache/get_pip_%s.py' % pip_version.replace(".", "_"))

    temp_path = cache_path + '.download'



    if os.path.exists(cache_path):

        log('Using cached pip %s bootstrap script: %s' % (pip_version, cache_path))

    else:

        log('Downloading pip %s bootstrap script: %s' % (pip_version, url))



        make_dirs(os.path.dirname(cache_path))



        try:

            download_file(url, temp_path)

        except Exception as ex:

            raise ApplicationError(("""
Download failed: %s

The bootstrap script can be manually downloaded and saved to: %s

If you're behind a proxy, consider commenting on the following GitHub issue:

https://github.com/ansible/ansible/issues/77304
""" % (ex, cache_path)).strip())



        shutil.move(temp_path, cache_path)



        log('Cached pip %s bootstrap script: %s' % (pip_version, cache_path))



    env = common_pip_environment()

    env.update(GET_PIP=cache_path)



    pip_options = common_pip_options()

    pip_options.extend(packages)



    if not setuptools:

        pip_options.append('--no-setuptools')



    if not wheel:

        pip_options.append('--no-wheel')



    command = [sys.executable, pip] + pip_options



    execute_command(command, env=env)





def install(pip: str, options: dict[str, t.Any]) -> None:

    

    requirements = options['requirements']

    constraints = options['constraints']

    packages = options['packages']



    del options



    tempdir = tempfile.mkdtemp(prefix='ansible-test-', suffix='-requirements')



    try:

        pip_options = common_pip_options()

        pip_options.extend(packages)



        for path, content in requirements:

            if path.split(os.sep)[0] in ('test', 'requirements'):

                                                                                                                                     

                                                                                                           

                                                                                                      

                                                                                      

                for pre_build in parse_pre_build_instructions(content):

                    pre_build.execute(pip)



            write_text_file(os.path.join(tempdir, path), content, True)

            pip_options.extend(['-r', path])



        for path, content in constraints:

            write_text_file(os.path.join(tempdir, path), content, True)

            pip_options.extend(['-c', path])



        command = [sys.executable, pip, 'install'] + pip_options



        env = common_pip_environment()



        execute_command(command, env=env, cwd=tempdir)

    finally:

        remove_tree(tempdir)





class PreBuild:

    



    def __init__(self, requirement):                       

        self.requirement = requirement

        self.constraints = []                   



    def execute(self, pip):                       

        

        tempdir = tempfile.mkdtemp(prefix='ansible-test-', suffix='-pre-build')



        try:

            pip_options = common_pip_options()

            pip_options.append(self.requirement)



            constraints = '\n'.join(self.constraints) + '\n'

            constraints_path = os.path.join(tempdir, 'constraints.txt')



            write_text_file(constraints_path, constraints, True)



            env = common_pip_environment()

            env.update(PIP_CONSTRAINT=constraints_path)



            command = [sys.executable, pip, 'wheel'] + pip_options



            execute_command(command, env=env, cwd=tempdir)

        finally:

            remove_tree(tempdir)





def parse_pre_build_instructions(requirements):                                 

    

                                                                                   

                                                                          



    pre_build_prefix = '# pre-build '

    pre_build_requirement_prefix = pre_build_prefix + 'requirement: '

    pre_build_constraint_prefix = pre_build_prefix + 'constraint: '



    lines = requirements.splitlines()

    pre_build_lines = [line for line in lines if line.startswith(pre_build_prefix)]



    instructions = []                        



    for line in pre_build_lines:

        if line.startswith(pre_build_requirement_prefix):

            instructions.append(PreBuild(line[len(pre_build_requirement_prefix):]))

        elif line.startswith(pre_build_constraint_prefix):

            instructions[-1].constraints.append(line[len(pre_build_constraint_prefix):])

        else:

            raise RuntimeError('Unsupported pre-build comment: ' + line)



    return instructions





def uninstall(pip: str, options: dict[str, t.Any]) -> None:

    

    packages = options['packages']

    ignore_errors = options['ignore_errors']



    del options



    pip_options = common_pip_options()

    pip_options.extend(packages)



    command = [sys.executable, pip, 'uninstall', '-y'] + pip_options



    env = common_pip_environment()



    try:

        execute_command(command, env=env, capture=True)

    except SubprocessError:

        if not ignore_errors:

            raise





                            

def version(pip: str, options: dict[str, t.Any]) -> None:

    

    del options



    pip_options = common_pip_options()



    command = [sys.executable, pip, '-V'] + pip_options



    env = common_pip_environment()



    execute_command(command, env=env, capture=True)





def common_pip_environment():                                

    

    env = os.environ.copy()



                                                                                                                    

                                                                         

                                                                                                 

                                                                          

                                                                                                                                          

                                                                                                                         

    env.update(PIP_BREAK_SYSTEM_PACKAGES='1')



    return env





def common_pip_options():                           

    

    return [

        '--disable-pip-version-check',

    ]





def devnull():                           

    

    try:

        return devnull.file                              

    except AttributeError:

        devnull.file = open(os.devnull, 'w+b')                                                                     



    return devnull.file                              





def download_file(url, path):                            

    

    with open(to_bytes(path), 'wb') as saved_file:

        with contextlib.closing(urllib.request.urlopen(url)) as download:

            shutil.copyfileobj(download, saved_file)





class ApplicationError(Exception):

    





class SubprocessError(ApplicationError):

    



    def __init__(self, cmd, status, stdout, stderr):                                              

        message = 'A command failed with status %d: %s' % (status, shlex.join(cmd))



        if stderr:

            message += '\n>>> Standard Error\n%s' % stderr.strip()



        if stdout:

            message += '\n>>> Standard Output\n%s' % stdout.strip()



        super(SubprocessError, self).__init__(message)





def log(message, verbosity=0):                            

    

    if verbosity > VERBOSITY:

        return



    print(message, file=CONSOLE)

    CONSOLE.flush()





def execute_command(cmd, cwd=None, capture=False, env=None):                                                                                    

    

    log('Execute command: %s' % shlex.join(cmd), verbosity=1)



    cmd_bytes = [to_bytes(c) for c in cmd]



    if capture:

        stdout = subprocess.PIPE

        stderr = subprocess.PIPE

    else:

        stdout = None

        stderr = None



    cwd_bytes = to_optional_bytes(cwd)

    process = subprocess.Popen(cmd_bytes, cwd=cwd_bytes, stdin=devnull(), stdout=stdout, stderr=stderr, env=env)                                       

    stdout_bytes, stderr_bytes = process.communicate()

    stdout_text = to_optional_text(stdout_bytes) or u''

    stderr_text = to_optional_text(stderr_bytes) or u''



    if process.returncode != 0:

        raise SubprocessError(cmd, process.returncode, stdout_text, stderr_text)





def write_text_file(path, content, create_directories=False):                                  

    

    if create_directories:

        make_dirs(os.path.dirname(path))



    with open_binary_file(path, 'wb') as file_obj:

        file_obj.write(to_bytes(content))





def remove_tree(path):                       

    

    try:

        shutil.rmtree(to_bytes(path))

    except FileNotFoundError:

        pass





def make_dirs(path):                       

    

    os.makedirs(to_bytes(path), exist_ok=True)





def open_binary_file(path, mode='rb'):                                   

    

    if 'b' not in mode:

        raise Exception('mode must include "b" for binary files: %s' % mode)



    return io.open(to_bytes(path), mode)                                                            





def to_optional_bytes(value, errors='strict'):                                                             

    

    return None if value is None else to_bytes(value, errors)





def to_optional_text(value, errors='strict'):                                                              

    

    return None if value is None else to_text(value, errors)





def to_bytes(value, errors='strict'):                                     

    

    if isinstance(value, bytes):

        return value



    if isinstance(value, Text):

        return value.encode(ENCODING, errors)



    raise Exception('value is not bytes or text: %s' % type(value))





def to_text(value, errors='strict'):                                      

    

    if isinstance(value, bytes):

        return value.decode(ENCODING, errors)



    if isinstance(value, Text):

        return value



    raise Exception('value is not bytes or text: %s' % type(value))





PAYLOAD = b'{payload}'                                                                                       



if __name__ == '__main__':

    main()

