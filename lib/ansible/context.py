                                                              

                                                                                            



"""
Context of the running Ansible.

In the future we *may* create Context objects to allow running multiple Ansible plays in parallel
with different contexts but that is currently out of scope as the Ansible library is just for
running the ansible command line tools.

These APIs are still in flux so do not use them unless you are willing to update them with every Ansible release
"""

from __future__ import annotations



from collections.abc import Mapping, Set



from ansible.module_utils.common.collections import is_sequence

from ansible.utils.context_objects import CLIArgs, GlobalCLIArgs





__all__ = ('CLIARGS',)



                                                                                              

                          

CLIARGS = CLIArgs({})





                                                                                            

                                                                 

def _init_global_context(cli_args):

    

    global CLIARGS

    CLIARGS = GlobalCLIArgs.from_options(cli_args)





def cliargs_deferred_get(key, default=None, shallowcopy=False):

    

    def inner():

        value = CLIARGS.get(key, default=default)

        if not shallowcopy:

            return value

        elif is_sequence(value):

            return value[:]

        elif isinstance(value, (Mapping, Set)):

            return value.copy()

        return value

    return inner

