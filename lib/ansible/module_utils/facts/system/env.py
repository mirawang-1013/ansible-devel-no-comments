                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import os

import typing as t



from ansible.module_utils._internal import _no_six

from ansible.module_utils.facts.collector import BaseFactCollector





class EnvFactCollector(BaseFactCollector):

    name = 'env'

    _fact_ids = set()                    



    def collect(self, module=None, collected_facts=None):

        env_facts = {}

        env_facts['env'] = {}



        for k, v in os.environ.items():

            env_facts['env'][k] = v



        return env_facts





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "iteritems")

