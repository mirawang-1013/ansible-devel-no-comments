                       

                                                

                                                                                            



from __future__ import annotations



import typing as t



from ansible.plugins.action import ActionBase





class CannotBePickled:

    def __getstate__(self) -> t.NoReturn:

        raise Exception('pickle intentionally not supported')





class ActionModule(ActionBase):



    def run(self, tmp=None, task_vars=None):

        return {'obj': CannotBePickled()}

