                                                      

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import sys

import typing as t



from ansible.module_utils.facts.utils import get_file_content

from ansible.module_utils.facts.network.base import NetworkCollector





class NvmeInitiatorNetworkCollector(NetworkCollector):

    name = 'nvme'

    _fact_ids = set()                    



    def collect(self, module=None, collected_facts=None):

        



        nvme_facts = {}

        nvme_facts['hostnqn'] = ""

        if sys.platform.startswith('linux'):

            for line in get_file_content('/etc/nvme/hostnqn', '').splitlines():

                if line.startswith('#') or line.startswith(';') or line.strip() == '':

                    continue

                if line.startswith('nqn.'):

                    nvme_facts['hostnqn'] = line

                    break

        return nvme_facts

