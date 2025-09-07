                                                                        

 

                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

 

                                                                        

""" This manages remote shared Ansible objects, mainly roles"""



from __future__ import annotations



import os



import ansible.constants as C

from ansible import context

from ansible.module_utils.common.text.converters import to_bytes

from ansible.module_utils.common.yaml import yaml_load



                              

                            





def get_collections_galaxy_meta_info():

    meta_path = os.path.join(os.path.dirname(__file__), 'data', 'collections_galaxy_meta.yml')

    with open(to_bytes(meta_path, errors='surrogate_or_strict'), 'rb') as galaxy_obj:

        return yaml_load(galaxy_obj)





class Galaxy(object):

    



    def __init__(self):

                                                                                                       



                                                              

        roles_path = context.CLIARGS.get('roles_path', C.DEFAULT_ROLES_PATH)

                                                                     

        self.roles_paths = roles_path



        self.roles = {}



                                           

        this_dir, this_filename = os.path.split(__file__)

        type_path = context.CLIARGS.get('role_type', 'default')

        if type_path == 'default':

            type_path = os.path.join(type_path, context.CLIARGS.get('type'))



        self.DATA_PATH = os.path.join(this_dir, 'data', type_path)



    @property

    def default_role_skeleton_path(self):

        return self.DATA_PATH



    def add_role(self, role):

        self.roles[role.name] = role



    def remove_role(self, role_name):

        del self.roles[role_name]

