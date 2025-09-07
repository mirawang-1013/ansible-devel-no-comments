                                                         

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import unittest

from unittest.mock import MagicMock, Mock

from ansible.plugins.action.raw import ActionModule

from ansible.playbook.task import Task

from ansible.plugins.loader import connection_loader





class TestCopyResultExclude(unittest.TestCase):



    def setUp(self):

        self.play_context = Mock()

        self.play_context.shell = 'sh'

        self.connection = connection_loader.get('local', self.play_context)



    def tearDown(self):

        pass



    def _build_task(self):



        task = MagicMock(Task)

        task.async_val = False

        task.diff = False

        task.check_mode = False

        task.environment = None

        task.args = {'_raw_params': 'Args1'}



        return task

                                                                                               

                                                                                                               

                                                

                                                            

                                                       



    def test_raw_executable_is_not_empty_string(self):



        task = self._build_task()



        self.mock_am = ActionModule(task, self.connection, self.play_context, loader=None, templar=None, shared_loader_obj=None)

        self.mock_am._low_level_execute_command = Mock(return_value={})

        self.mock_am.display = Mock()

        self.mock_am._admin_users = ['root', 'toor']



        self.mock_am.run()

        self.mock_am._low_level_execute_command.assert_called_with('Args1', executable=False)



    def test_raw_check_mode_is_True(self):



        task = self._build_task()

        task.check_mode = True



        self.mock_am = ActionModule(task, self.connection, self.play_context, loader=None, templar=None, shared_loader_obj=None)



    def test_raw_test_environment_is_None(self):



        task = self._build_task()



        self.mock_am = ActionModule(task, self.connection, self.play_context, loader=None, templar=None, shared_loader_obj=None)

        self.mock_am._low_level_execute_command = Mock(return_value={})

        self.mock_am.display = Mock()



        self.assertEqual(task.environment, None)



    def test_raw_task_vars_is_not_None(self):



        task = self._build_task()



        self.mock_am = ActionModule(task, self.connection, self.play_context, loader=None, templar=None, shared_loader_obj=None)

        self.mock_am._low_level_execute_command = Mock(return_value={})

        self.mock_am.display = Mock()



        self.mock_am.run(task_vars={'a': 'b'})

        self.assertEqual(task.environment, None)

