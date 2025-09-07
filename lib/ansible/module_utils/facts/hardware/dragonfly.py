                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.module_utils.facts.hardware.base import HardwareCollector

from ansible.module_utils.facts.hardware.freebsd import FreeBSDHardware





class DragonFlyHardwareCollector(HardwareCollector):

                                                                                       

    _fact_class = FreeBSDHardware

    _platform = 'DragonFly'

