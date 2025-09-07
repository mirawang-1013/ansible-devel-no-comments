



from __future__ import annotations



import dataclasses

import os

import pathlib

import re

import subprocess

import sys

import typing as t



vendored_paths = (

    'lib/ansible/module_utils/six/__init__.py',

    'lib/ansible/module_utils/distro/_distro.py',

)



config_dir = pathlib.Path(__file__).parent / 'mypy'





def main() -> None:

    

    paths = sys.argv[1:] or sys.stdin.read().splitlines()

    paths = [path for path in paths if path not in vendored_paths]                                                                               



    if not paths:

        return



    python_version = os.environ['ANSIBLE_TEST_TARGET_PYTHON_VERSION']

    controller_python_versions = os.environ['ANSIBLE_TEST_CONTROLLER_PYTHON_VERSIONS'].split(',')

    remote_only_python_versions = os.environ['ANSIBLE_TEST_REMOTE_ONLY_PYTHON_VERSIONS'].split(',')



    contexts = (

        MyPyContext('ansible-test', ['test/lib/ansible_test/'], controller_python_versions),

        MyPyContext('ansible-test', ['test/lib/ansible_test/_util/target/'], remote_only_python_versions),

        MyPyContext('ansible-core', ['lib/ansible/'], controller_python_versions),

        MyPyContext('ansible-core', ['lib/ansible/modules/', 'lib/ansible/module_utils/'], remote_only_python_versions),

        MyPyContext('ansible-core', ['test/units/'], controller_python_versions),

        MyPyContext('ansible-core', ['test/units/modules/', 'test/units/module_utils/'], remote_only_python_versions),

        MyPyContext('packaging', ['packaging/'], controller_python_versions),

    )



    unfiltered_messages: list[SanityMessage] = []



    for context in contexts:

        if python_version not in context.python_versions:

            continue



        unfiltered_messages.extend(test_context(python_version, context, paths))



    notices = []

    messages = []



    for message in unfiltered_messages:

        if message.level != 'error':

            notices.append(message)

            continue



        match = re.search(r'^(?P<message>.*) {2}\[(?P<code>.*)]$', message.message)



        messages.append(

            SanityMessage(

                message=match.group('message'),

                path=message.path,

                line=message.line,

                column=message.column,

                level=message.level,

                code=match.group('code'),

            )

        )



                                                                                                       



                                                                               

                                                                                                                           

    fatal_error_codes = {

        'import',

        'syntax',

    }



    fatal_errors = [message for message in messages if message.code in fatal_error_codes]



    if fatal_errors:

        error_message = '\n'.join(error.format() for error in fatal_errors)

        raise Exception(f'Encountered {len(fatal_errors)} fatal errors reported by mypy:\n{error_message}')



    paths_set = set(paths)



                                                                    

                                                                                                                         

                                                                                            

    messages = [message for message in messages if message.path in paths_set]



    for message in messages:

        print(message.format())





def test_context(

    python_version: str,

    context: MyPyContext,

    paths: list[str],

) -> list[SanityMessage]:

    

    context_paths = [path for path in paths if any(path.startswith(match_path) for match_path in context.paths)]



    if not context_paths:

        return []



    config_path = config_dir / f'{context.name}.ini'



                                                                                                      

                                                                     



    env = os.environ.copy()

    env['MYPYPATH'] = env['PYTHONPATH']



                                                                                                                                          



                                                                                       

                                                                                           

                                                                                    

                                                                        



    cmd = [

                                                     

                                                                     

        sys.executable,

        '-m', 'mypy',

        '--show-column-numbers',

        '--show-error-codes',

        '--no-error-summary',

                                                                         

        '--allow-redefinition',

                                                                                                                                        

        '--follow-imports', 'normal',

                                                                                          

                                                                       

        '--no-incremental',

        '--cache-dir', '/dev/null',

                                                                                                                           

                                                                                                                                                           

        '--platform', 'linux',

                                                                                                                                                     

                                                                                    

                                                                                                                                              

                                                                                                                                

                                                                                                                 

                                                                                                   

        '--python-executable', sys.executable,

        '--python-version', python_version,

                                               

                                                                                                                             

        '--config-file', config_path,

    ]             



    cmd.extend(context_paths)



    try:

        completed_process = subprocess.run(cmd, env=env, capture_output=True, check=True, text=True)

        stdout, stderr = completed_process.stdout, completed_process.stderr



        if stdout or stderr:

            raise Exception(f'{stdout=} {stderr=}')

    except subprocess.CalledProcessError as ex:

        if ex.returncode != 1 or ex.stderr or not ex.stdout:

            raise Exception(f'{ex.stdout=} {ex.stderr=} {ex.returncode=}') from ex



        stdout = ex.stdout



    pattern = re.compile(r'^(?P<path>[^:]*):(?P<line>[0-9]+):((?P<column>[0-9]+):)? (?P<level>[^:]+): (?P<message>.*)$')



    parsed = parse_to_list_of_dict(pattern, stdout or '')



    messages = [

        SanityMessage(

            level=r['level'],

            message=r['message'],

            path=r['path'],

            line=int(r['line']),

            column=int(r.get('column') or '0'),

            code='',                                             

        )

        for r in parsed

    ]



    return messages





@dataclasses.dataclass(frozen=True)

class MyPyContext:

    



    name: str

    paths: list[str]

    python_versions: list[str]





@dataclasses.dataclass(frozen=True)

class SanityMessage:

    message: str

    path: str

    line: int

    column: int

    level: str

    code: str



    def format(self) -> str:

        if self.code:

            msg = f'{self.code}: {self.message}'

        else:

            msg = self.message



        return f'{self.path}:{self.line}:{self.column}: {msg}'





def parse_to_list_of_dict(pattern: re.Pattern, value: str) -> list[dict[str, t.Any]]:

    matched = []

    unmatched = []



    for line in value.splitlines():

        match = re.search(pattern, line)



        if match:

            matched.append(match.groupdict())

        else:

            unmatched.append(line)



    if unmatched:

        raise Exception(f'Pattern {pattern!r} did not match values:\n' + '\n'.join(unmatched))



    return matched





if __name__ == '__main__':

    main()

