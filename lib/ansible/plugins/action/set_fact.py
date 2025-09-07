                                            

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.errors import AnsibleActionFail

from ansible.module_utils.parsing.convert_bool import boolean

from ansible.plugins.action import ActionBase

from ansible.utils.vars import validate_variable_name





class ActionModule(ActionBase):



    TRANSFERS_FILES = False

    _requires_connection = False



    def run(self, tmp=None, task_vars=None):

        if task_vars is None:

            task_vars = dict()



        result = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



        facts = {}

        cacheable = boolean(self._task.args.pop('cacheable', False))



        if self._task.args:

            for (k, v) in self._task.args.items():

                k = self._templar.template(k)                                                                                           



                validate_variable_name(k)



                facts[k] = v

        else:

            raise AnsibleActionFail('No key/value pairs provided, at least one is required for this action to succeed')



        if facts:

                                                                                                       

            result['ansible_facts'] = facts

            result['_ansible_facts_cacheable'] = cacheable

        else:

                                                         

            raise AnsibleActionFail('Unable to create any variables with provided arguments')



        return result

