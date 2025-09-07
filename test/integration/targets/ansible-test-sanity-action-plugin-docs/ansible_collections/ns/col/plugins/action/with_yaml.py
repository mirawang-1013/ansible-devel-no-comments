                                    

                                                                                            



from __future__ import annotations



from ansible.plugins.action import ActionBase





class ActionModule(ActionBase):

    def run(self, tmp, task_vars):

        return {"changed": False}

