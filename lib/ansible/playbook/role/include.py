                                                

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.errors import AnsibleError, AnsibleParserError

from ansible.playbook.delegatable import Delegatable

from ansible.playbook.role.definition import RoleDefinition





__all__ = ['RoleInclude']





class RoleInclude(RoleDefinition, Delegatable):



    



    def __init__(self, play=None, role_basedir=None, variable_manager=None, loader=None, collection_list=None):

        super(RoleInclude, self).__init__(play=play, role_basedir=role_basedir, variable_manager=variable_manager,

                                          loader=loader, collection_list=collection_list)



    @staticmethod

    def load(data, play, current_role_path=None, parent_role=None, variable_manager=None, loader=None, collection_list=None):



        if not (isinstance(data, str) or isinstance(data, dict)):

            raise AnsibleParserError("Invalid role definition.", obj=data)



        if isinstance(data, str) and ',' in data:

            raise AnsibleError("Invalid old style role requirement: %s" % data)



        ri = RoleInclude(play=play, role_basedir=current_role_path, variable_manager=variable_manager, loader=loader, collection_list=collection_list)

        return ri.load_data(data, variable_manager=variable_manager, loader=loader)

