                                                     

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



from ansible import constants as C

from ansible.plugins.action import ActionBase

from ansible.utils.vars import merge_hash





class ActionModule(ActionBase):



    _supports_check_mode = True

    _supports_async = True



    def run(self, tmp=None, task_vars=None):



                                                                                                     

        result = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



        wrap_async = self._task.async_val and not self._connection.has_native_async



                  

        result = merge_hash(result, self._execute_module(task_vars=task_vars, wrap_async=wrap_async))



                                                                         

                                                                                

        if self._task.action in C._ACTION_SETUP:

            result['_ansible_verbose_override'] = True



        if not wrap_async:

                                                

            self._remove_tmp_path(self._connection._shell.tmpdir)



        return result

