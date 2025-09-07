                                      

                                                                                            



from __future__ import annotations



from ansible.errors import AnsibleActionFail

from ansible.plugins.action import ActionBase





class ActionModule(ActionBase):



    def run(self, tmp=None, task_vars=None):

        del tmp                                



                                                                    

        self._task.args['_uses_shell'] = True



                                                                       

                                   

        if "expand_argument_vars" in self._task.args:

            raise AnsibleActionFail(f"Unsupported parameters for ({self._task.action}) module: expand_argument_vars")



        command_action = self._shared_loader_obj.action_loader.get('ansible.legacy.command',

                                                                   task=self._task,

                                                                   connection=self._connection,

                                                                   play_context=self._play_context,

                                                                   loader=self._loader,

                                                                   templar=self._templar,

                                                                   shared_loader_obj=self._shared_loader_obj)

        result = command_action.run(task_vars=task_vars)



        return result

