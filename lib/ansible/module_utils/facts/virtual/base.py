                                       

                       

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import typing as t



from ansible.module_utils.facts.collector import BaseFactCollector





class Virtual:

    

    platform = 'Generic'



                                          

    def __init__(self, module, load_on_init=False):

        self.module = module



                                                                     

    def populate(self, collected_facts=None):

        virtual_facts = self.get_virtual_facts()



        return virtual_facts



    def get_virtual_facts(self):

        virtual_facts = {

            'virtualization_type': '',

            'virtualization_role': '',

            'virtualization_tech_guest': set(),

            'virtualization_tech_host': set(),

        }

        return virtual_facts





class VirtualCollector(BaseFactCollector):

    name = 'virtual'

    _fact_class = Virtual

    _fact_ids = set([

        'virtualization_type',

        'virtualization_role',

        'virtualization_tech_guest',

        'virtualization_tech_host',

    ])                    



    def collect(self, module=None, collected_facts=None):

        collected_facts = collected_facts or {}

        if not module:

            return {}



                                                                       

        facts_obj = self._fact_class(module)



        facts_dict = facts_obj.populate(collected_facts=collected_facts)



        return facts_dict

