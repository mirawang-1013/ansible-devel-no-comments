                            

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

                                             

from __future__ import annotations



DOCUMENTATION = """
    vars: custom_adj_vars
    version_added: "2.10"
    short_description: load host and group vars
    description: test loading host and group vars from a collection
    options:
      stage:
        default: all
        choices: ['all', 'inventory', 'task']
        type: str
        ini:
          - key: stage
            section: custom_adj_vars
        env:
          - name: ANSIBLE_VARS_PLUGIN_STAGE
"""



from ansible.plugins.vars import BaseVarsPlugin





class VarsModule(BaseVarsPlugin):



    def get_vars(self, loader, path, entities, cache=True):

        super(VarsModule, self).get_vars(loader, path, entities)

        return {'collection': 'adjacent', 'adj_var': 'value'}

