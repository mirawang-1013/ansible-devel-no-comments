                                      

                                                                                            



from __future__ import annotations



from ansible.plugins.action import ActionBase

from ansible.utils.vars import merge_hash





class ActionModule(ActionBase):



    def run(self, tmp=None, task_vars=None):

        self._supports_async = True

        results = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



        wrap_async = self._task.async_val and not self._connection.has_native_async

                                                                                                                            

                                                                

        results = merge_hash(results, self._execute_module(module_name='ansible.legacy.command', task_vars=task_vars, wrap_async=wrap_async))



        if not wrap_async:

                                                

            self._remove_tmp_path(self._connection._shell.tmpdir)



        return results

