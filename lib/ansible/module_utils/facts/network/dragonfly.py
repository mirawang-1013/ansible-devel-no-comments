                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.module_utils.facts.network.base import NetworkCollector

from ansible.module_utils.facts.network.generic_bsd import GenericBsdIfconfigNetwork





class DragonFlyNetwork(GenericBsdIfconfigNetwork):

    

    platform = 'DragonFly'





class DragonFlyNetworkCollector(NetworkCollector):

    _fact_class = DragonFlyNetwork

    _platform = 'DragonFly'

