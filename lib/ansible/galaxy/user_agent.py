                                      

                                                                                            



from __future__ import annotations



import platform

import sys



from ansible.module_utils.ansible_release import __version__ as ansible_version





def user_agent():

    



    python_version = sys.version_info

    return u"ansible-galaxy/{ansible_version} ({platform}; python:{py_major}.{py_minor}.{py_micro})".format(

        ansible_version=ansible_version,

        platform=platform.system(),

        py_major=python_version.major,

        py_minor=python_version.minor,

        py_micro=python_version.micro,

    )

