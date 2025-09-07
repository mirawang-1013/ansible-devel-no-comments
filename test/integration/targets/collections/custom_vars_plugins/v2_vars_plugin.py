                            

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

                                             

from __future__ import annotations



DOCUMENTATION = """
    vars: v2_vars_plugin
    version_added: "2.10"
    short_description: load host and group vars
    description:
      - Third party vars plugin to test loading host and group vars without enabling and with a plugin-specific stage option
    options:
      stage:
        choices: ['all', 'inventory', 'task']
        type: str
        ini:
          - key: stage
            section: other_vars_plugin
        env:
          - name: ANSIBLE_VARS_PLUGIN_STAGE
"""



from ansible.plugins.vars import BaseVarsPlugin





class VarsModule(BaseVarsPlugin):



    def get_vars(self, loader, path, entities, cache=True):

        super(VarsModule, self).get_vars(loader, path, entities)

        return {'collection': False, 'name': 'v2_vars_plugin', 'v2_vars_plugin': True}

