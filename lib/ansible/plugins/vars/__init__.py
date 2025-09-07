                                                          

                                                             

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



from ansible.plugins import AnsiblePlugin

from ansible.utils.path import basedir

from ansible.utils.display import Display



display = Display()





class BaseVarsPlugin(AnsiblePlugin):



    

    is_stateless = False



    def __init__(self):

        

        super(BaseVarsPlugin, self).__init__()

        self._display = display



    def get_vars(self, loader, path, entities):

        

        self._basedir = basedir(path)

