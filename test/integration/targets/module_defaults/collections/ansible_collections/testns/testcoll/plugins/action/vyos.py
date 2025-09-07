                                      

                                                                                            



from __future__ import annotations



from ansible.plugins.action.normal import ActionModule as ActionBase





class ActionModule(ActionBase):



    def run(self, tmp=None, task_vars=None):



        result = super(ActionModule, self).run(tmp, task_vars)

        result['action_plugin'] = 'vyos'



        return result

