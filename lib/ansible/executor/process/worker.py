                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import io

import os

import signal

import sys

import textwrap

import traceback

import types

import typing as t



from multiprocessing.queues import Queue



from ansible._internal import _task

from ansible._internal._errors import _error_utils

from ansible.errors import AnsibleError

from ansible.executor.task_executor import TaskExecutor

from ansible.executor.task_queue_manager import FinalQueue, STDIN_FILENO, STDOUT_FILENO, STDERR_FILENO

from ansible.executor.task_result import _RawTaskResult

from ansible.inventory.host import Host

from ansible.module_utils.common.text.converters import to_text

from ansible.parsing.dataloader import DataLoader

from ansible.playbook.task import Task

from ansible.playbook.play_context import PlayContext

from ansible.utils.context_objects import CLIArgs

from ansible.utils.display import Display

from ansible.utils.multiprocessing import context as multiprocessing_context

from ansible.vars.manager import VariableManager



__all__ = ['WorkerProcess']



display = Display()



current_worker = None





class WorkerQueue(Queue):

    

    def get(self, *args, **kwargs):

        result = super(WorkerQueue, self).get(*args, **kwargs)

        if isinstance(result, AnsibleError):

            raise result

        return result





class WorkerProcess(multiprocessing_context.Process):                              

    



    def __init__(

            self,

            *,

            final_q: FinalQueue,

            task_vars: dict,

            host: Host,

            task: Task,

            play_context: PlayContext,

            loader: DataLoader,

            variable_manager: VariableManager,

            shared_loader_obj: types.SimpleNamespace,

            worker_id: int,

            cliargs: CLIArgs

    ) -> None:



        super(WorkerProcess, self).__init__()

                                                       

        self._final_q = final_q

        self._task_vars = task_vars

        self._host = host

        self._task = task

        self._play_context = play_context

        self._loader = loader

        self._variable_manager = variable_manager

        self._shared_loader_obj = shared_loader_obj



                                                                                                                      

                                                                 

        self._loader._tempfiles = set()



        self.worker_queue = WorkerQueue(ctx=multiprocessing_context)

        self.worker_id = worker_id



        self._cliargs = cliargs



    def _term(self, signum, frame) -> None:

        

        os.killpg(self.pid, signum)



    def start(self) -> None:

        



                                                                                                    

        with display._lock:

            super(WorkerProcess, self).start()

                                                               

                                             

                                                    

        signal.signal(signal.SIGTERM, self._term)

        signal.signal(signal.SIGINT, self._term)



    def _hard_exit(self, e: str) -> t.NoReturn:

        



        try:

            display.debug(u"WORKER HARD EXIT: %s" % to_text(e))

        except BaseException:

                                                                            

                                                                            

                                             

            pass



        os._exit(1)



    def _detach(self) -> None:

        

        try:

            os.setsid()

                                                                                                       

            for fds, mode in (

                    ((STDIN_FILENO,), os.O_RDWR | os.O_NONBLOCK),

                    ((STDOUT_FILENO, STDERR_FILENO), os.O_WRONLY),

            ):

                stdio = os.open(os.devnull, mode)

                for fd in fds:

                    os.dup2(stdio, fd)

                os.close(stdio)

            sys.stdout = io.StringIO()

            sys.stderr = io.StringIO()

            sys.stdin = os.fdopen(STDIN_FILENO, 'r', closefd=False)

                                                         

                                                                          

                                                              

            sys.stdin.close()

        except Exception as e:

            display.debug(f'Could not detach from stdio: {traceback.format_exc()}')

            display.error(f'Could not detach from stdio: {e}')

            os._exit(1)



    def run(self) -> None:

        

                                                                                         

        display.set_queue(self._final_q)

        self._detach()

        try:

            with _task.TaskContext(self._task):

                return self._run()

        except BaseException:

            self._hard_exit(traceback.format_exc())



    def _run(self) -> None:

        



        global current_worker



        current_worker = self



        executor_result = TaskExecutor(

            self._host,

            self._task,

            self._task_vars,

            self._play_context,

            self._loader,

            self._shared_loader_obj,

            self._final_q,

            self._variable_manager,

        ).run()



        self._host.vars = dict()

        self._host.groups = []



        for name, stdio in (('stdout', sys.stdout), ('stderr', sys.stderr)):

            if data := stdio.getvalue():                            

                display.warning(

                    (

                        f'WorkerProcess for [{self._host}/{self._task}] errantly sent data directly to {name} instead of using Display:\n'

                        f'{textwrap.indent(data[:256], "    ")}\n'

                    ),

                    formatted=True

                )



        try:

            self._final_q.send_task_result(_RawTaskResult(

                host=self._host,

                task=self._task,

                return_data=executor_result,

                task_fields=self._task.dump_attrs(),

            ))

        except Exception as ex:

            try:

                raise AnsibleError("Task result omitted due to queue send failure.") from ex

            except Exception as ex_wrapper:

                self._final_q.send_task_result(_RawTaskResult(

                    host=self._host,

                    task=self._task,

                                                                                                                                                        

                    return_data=_error_utils.result_dict_from_exception(ex_wrapper),

                    task_fields={},                                                                                

                ))

