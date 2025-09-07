                                                          

                                       

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



from ansible.plugins.action import ActionBase





class ActionModule(ActionBase):

    



    TRANSFERS_FILES = False

    _VALID_ARGS = frozenset(('msg',))

    _requires_connection = False



    def run(self, tmp=None, task_vars=None):

        if task_vars is None:

            task_vars = dict()



        result = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



        msg = 'Failed as requested from task'

        if self._task.args and 'msg' in self._task.args:

            msg = self._task.args.get('msg')



        result['failed'] = True

        result['msg'] = msg

        return result

