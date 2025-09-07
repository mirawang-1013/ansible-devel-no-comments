                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import typing as t



from ansible.module_utils.facts.collector import BaseFactCollector





class Network:

    

    platform = 'Generic'



                                            

    def __init__(self, module, load_on_init=False):

        self.module = module



                                                

    def populate(self, collected_facts=None):

        return {}





class NetworkCollector(BaseFactCollector):

                                                                                                         

    name = 'network'

    _fact_class = Network

    _fact_ids = set(['interfaces',

                     'default_ipv4',

                     'default_ipv6',

                     'all_ipv4_addresses',

                     'all_ipv6_addresses'])                    



    IPV6_SCOPE = {'0': 'global',

                  '10': 'host',

                  '20': 'link',

                  '40': 'admin',

                  '50': 'site',

                  '80': 'organization'}



    def collect(self, module=None, collected_facts=None):

        collected_facts = collected_facts or {}

        if not module:

            return {}



                                                                       

        facts_obj = self._fact_class(module)



        facts_dict = facts_obj.populate(collected_facts=collected_facts)



        return facts_dict

