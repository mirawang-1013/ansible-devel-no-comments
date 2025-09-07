                                      

                                                                                            



from __future__ import annotations



import os

import pathlib

import subprocess

import sys

import typing as t



from ansible.module_utils.common.text.converters import to_bytes

from ansible.module_utils._internal._ansiballz import _respawn



_ANSIBLE_PARENT_PATH = pathlib.Path(__file__).parents[3]





def has_respawned():

    return hasattr(sys.modules['__main__'], '_respawned')





def respawn_module(interpreter_path) -> t.NoReturn:

    



    if has_respawned():

        raise Exception('module has already been respawned')



                                                                                               

    payload = _respawn.create_payload()

    stdin_read, stdin_write = os.pipe()

    os.write(stdin_write, to_bytes(payload))

    os.close(stdin_write)

    rc = subprocess.call([interpreter_path, '--'], stdin=stdin_read)

    sys.exit(rc)                                        





def probe_interpreters_for_module(interpreter_paths, module_name):

    

    PYTHONPATH = os.getenv('PYTHONPATH', '')



    env = os.environ.copy()

    env.update({

        'PYTHONPATH': f'{_ANSIBLE_PARENT_PATH}:{PYTHONPATH}'.rstrip(': ')

    })



    for interpreter_path in interpreter_paths:

        if not os.path.exists(interpreter_path):

            continue

        try:

            rc = subprocess.call(

                [

                    interpreter_path,

                    '-c',

                    f'import {module_name}, ansible.module_utils.basic',

                ],

                env=env,

            )

            if rc == 0:

                return interpreter_path

        except Exception:

            continue



    return None

