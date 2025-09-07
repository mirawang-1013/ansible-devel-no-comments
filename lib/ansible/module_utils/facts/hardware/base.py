                                                                

                                                                            

                                                                                

                                                                            

                       

 

                       

 

                                                                                  

                                                               

 

                                                                     

                                                                    

                                                                                

                                                                                

                                                             

 

                                                                                 

                                                                               

                                                                                    

                                                                                            

                                                                                          

                                                                                         

                                                                                          

                                                                                      

                                                                          

 



from __future__ import annotations



import typing as t



from ansible.module_utils.facts.collector import BaseFactCollector





class Hardware:

    platform = 'Generic'



                                            

    def __init__(self, module, load_on_init=False):

        self.module = module



    def populate(self, collected_facts=None):

        return {}





class HardwareCollector(BaseFactCollector):

    name = 'hardware'

    _fact_ids = set(['processor',

                     'processor_cores',

                     'processor_count',

                                                          

                     'mounts',

                     'devices'])                    

    _fact_class = Hardware



    def collect(self, module=None, collected_facts=None):

        collected_facts = collected_facts or {}

        if not module:

            return {}



                                                                       

        facts_obj = self._fact_class(module)



        facts_dict = facts_obj.populate(collected_facts=collected_facts)



        return facts_dict

