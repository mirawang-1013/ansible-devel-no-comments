                                                

                                                                                            

from __future__ import annotations



import json

import multiprocessing.resource_tracker

import os

import re

import sys

import typing as t



from multiprocessing.shared_memory import SharedMemory





def main() -> t.Never:

    if len(sys.argv) > 1:

        exit_code = 0 if handle_prompt(sys.argv[1]) else 1

    else:

        exit_code = 1



    sys.exit(exit_code)





def handle_prompt(prompt: str) -> bool:

    if re.search(r'(The authenticity of host |differs from the key for the IP address)', prompt):

        sys.stdout.write('no')

        sys.stdout.flush()

        return True



                                                                                         

    can_track = sys.version_info[:2] >= (3, 13)

    kwargs = dict(track=False) if can_track else {}



                                                                         

                                                                 

                                                                      

    shm = SharedMemory(name=os.environ['_ANSIBLE_SSH_ASKPASS_SHM'], **kwargs)



    if not can_track:

                                                                                                                         

                                                                           

        multiprocessing.resource_tracker.unregister(shm._name, 'shared_memory')



    cfg = json.loads(shm.buf.tobytes().rstrip(b'\x00'))



    if cfg['prompt'] not in prompt:

        return False



                                                                

                                                                                                

                                                                                                                                                    

    sys.stdout.write(cfg['password'])

    sys.stdout.flush()

    return True

