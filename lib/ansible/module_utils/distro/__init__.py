                                                  

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  





"""
Compat distro library.
"""

from __future__ import annotations



                                                                            

_BUNDLED_METADATA = {"pypi_name": "distro", "version": "1.9.0"}



                                                  

                                                       

                                                                       

                                                                                                  





import sys

import types



try:

    import distro as _system_distro

except ImportError:

    _system_distro = None

else:

                                                                                

                                                                                

                                                                               

                                                        

    if not hasattr(_system_distro, 'id') or
       not isinstance(_system_distro.id, types.FunctionType):

        _system_distro = None



if _system_distro:

    distro = _system_distro

else:

                      

    from ansible.module_utils.distro import _distro as distro



sys.modules['ansible.module_utils.distro'] = distro

