                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



DOCUMENTATION = """
    name: debug
    short_description: Executes tasks in interactive debug session.
    description:
        - Task execution is 'linear' but controlled by an interactive debug session.
    version_added: "2.1"
    author: Kishin Yagami (!UNKNOWN)
"""



from ansible.plugins.strategy.linear import StrategyModule as LinearStrategyModule





class StrategyModule(LinearStrategyModule):

    def __init__(self, tqm):

        super(StrategyModule, self).__init__(tqm)

        self.debugger_active = True

