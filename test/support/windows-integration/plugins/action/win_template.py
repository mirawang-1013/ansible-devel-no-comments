                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.plugins.action import ActionBase

from ansible.plugins.action.template import ActionModule as TemplateActionModule





                                                                             

                                                                

class ActionModule(TemplateActionModule, ActionBase):

    DEFAULT_NEWLINE_SEQUENCE = '\r\n'

