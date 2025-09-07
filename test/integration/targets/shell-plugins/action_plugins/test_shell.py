                              



                                    

                                                                                            



from __future__ import annotations



from ansible.plugins.action import ActionBase





class ActionModule(ActionBase):



    def run(self, tmp=None, task_vars=None):

        result = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                

        result['shell'] = self._connection._shell.SHELL_FAMILY

        return result

