                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import dataclasses

import os

import sys

import tempfile

import threading

import time

import typing as t

import multiprocessing.queues



from ansible import constants as C

from ansible import context

from ansible.errors import AnsibleError, ExitCode, AnsibleCallbackError

from ansible._internal._errors._handler import ErrorHandler

from ansible.executor.play_iterator import PlayIterator

from ansible.executor.stats import AggregateStats

from ansible.executor.task_result import _RawTaskResult, _WireTaskResult

from ansible.inventory.data import InventoryData

from ansible.module_utils.common.text.converters import to_native

from ansible.parsing.dataloader import DataLoader

from ansible.playbook.play_context import PlayContext

from ansible.playbook.task import Task

from ansible.plugins.loader import callback_loader, strategy_loader, module_loader

from ansible.plugins.callback import CallbackBase

from ansible._internal._templating._engine import TemplateEngine

from ansible.vars.hostvars import HostVars

from ansible.vars.manager import VariableManager

from ansible.utils.display import Display

from ansible.utils.lock import lock_decorator

from ansible.utils.multiprocessing import context as multiprocessing_context



if t.TYPE_CHECKING:

    from ansible.executor.process.worker import WorkerProcess



__all__ = ['TaskQueueManager']



STDIN_FILENO = 0

STDOUT_FILENO = 1

STDERR_FILENO = 2



display = Display()





@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)

class CallbackSend:

    method_name: str

    wire_task_result: _WireTaskResult





class DisplaySend:

    def __init__(self, method, *args, **kwargs):

        self.method = method

        self.args = args

        self.kwargs = kwargs





@dataclasses.dataclass

class PromptSend:

    worker_id: int

    prompt: str

    private: bool = True

    seconds: int = None

    interrupt_input: t.Iterable[bytes] = None

    complete_input: t.Iterable[bytes] = None





class FinalQueue(multiprocessing.queues.SimpleQueue):

    def __init__(self, *args, **kwargs):

        kwargs['ctx'] = multiprocessing_context

        super().__init__(*args, **kwargs)



    def send_callback(self, method_name: str, task_result: _RawTaskResult) -> None:

        self.put(CallbackSend(method_name=method_name, wire_task_result=task_result.as_wire_task_result()))



    def send_task_result(self, task_result: _RawTaskResult) -> None:

        self.put(task_result.as_wire_task_result())



    def send_display(self, method, *args, **kwargs):

        self.put(

            DisplaySend(method, *args, **kwargs),

        )



    def send_prompt(self, **kwargs):

        self.put(

            PromptSend(**kwargs),

        )





class AnsibleEndPlay(Exception):

    def __init__(self, result):

        self.result = result





class TaskQueueManager:



    



    RUN_OK = ExitCode.SUCCESS

    RUN_ERROR = ExitCode.GENERIC_ERROR

    RUN_FAILED_HOSTS = ExitCode.HOST_FAILED

    RUN_UNREACHABLE_HOSTS = ExitCode.HOST_UNREACHABLE

    RUN_FAILED_BREAK_PLAY = 8                                     

    RUN_UNKNOWN_ERROR = 255                                                                                 



    _callback_dispatch_error_handler = ErrorHandler.from_config('_CALLBACK_DISPATCH_ERROR_BEHAVIOR')



    def __init__(

        self,

        inventory: InventoryData,

        variable_manager: VariableManager,

        loader: DataLoader,

        passwords: dict[str, str | None],

        stdout_callback_name: str | None = None,

        run_additional_callbacks: bool = True,

        run_tree: bool = False,

        forks: int | None = None,

    ) -> None:

        self._inventory = inventory

        self._variable_manager = variable_manager

        self._loader = loader

        self._stats = AggregateStats()

        self.passwords = passwords

        self._stdout_callback_name: str | None = stdout_callback_name or C.DEFAULT_STDOUT_CALLBACK

        self._run_additional_callbacks = run_additional_callbacks

        self._run_tree = run_tree

        self._forks = forks or 5



        self._callback_plugins: list[CallbackBase] = []

        self._start_at_done = False



                                                                                  

        if context.CLIARGS.get('module_path', False):

            for path in context.CLIARGS['module_path']:

                if path:

                    module_loader.add_directory(path)



                                                

        self._terminated = False



                                                                

        self._failed_hosts: dict[str, t.Literal[True]] = dict()

        self._unreachable_hosts: dict[str, t.Literal[True]] = dict()



        try:

            self._final_q = FinalQueue()

        except OSError as e:

            raise AnsibleError("Unable to use multiprocessing, this is normally caused by lack of access to /dev/shm: %s" % to_native(e))



        try:

                                                                                                       

            for fd in (STDIN_FILENO, STDOUT_FILENO, STDERR_FILENO):

                os.set_inheritable(fd, False)

        except Exception as ex:

            display.error_as_warning("failed to set stdio as non inheritable", exception=ex)



        self._callback_lock = threading.Lock()



                                                               

                                            

        self._connection_lockfile = tempfile.TemporaryFile()



    def _initialize_processes(self, num: int) -> None:

        self._workers: list[WorkerProcess | None] = [None] * num



    def load_callbacks(self):

        



        if self._callback_plugins:

            return



        if not self._stdout_callback_name:

            raise AnsibleError("No stdout callback name provided.")



        stdout_callback = callback_loader.get(self._stdout_callback_name)



        if not stdout_callback:

            raise AnsibleError(f"Could not load {self._stdout_callback_name!r} callback plugin.")



        stdout_callback._init_callback_methods()

        stdout_callback.set_options()



        self._callback_plugins.append(stdout_callback)



                                                                   

        plugin_types = {plugin_type.ansible_name: plugin_type for plugin_type in callback_loader.all(class_only=True)}



                                                                                                   

        for c in C.CALLBACKS_ENABLED:

                                                                                               

            plugin = callback_loader.get(c, class_only=True)



            if plugin:

                                                                        

                plugin_types.setdefault(plugin.ansible_name, plugin)

            else:

                display.warning("Skipping callback plugin '%s', unable to load" % c)



        plugin_types.pop(stdout_callback.ansible_name, None)



                                                                                                      

        for callback_plugin in plugin_types.values():

            callback_type = getattr(callback_plugin, 'CALLBACK_TYPE', '')

            callback_needs_enabled = getattr(callback_plugin, 'CALLBACK_NEEDS_ENABLED', getattr(callback_plugin, 'CALLBACK_NEEDS_WHITELIST', False))



                                                    

            cnames = getattr(callback_plugin, '_redirected_names', [])

            if cnames:

                                                                                                                                     

                callback_name = cnames[0]

            else:

                                               

                (callback_name, ext) = os.path.splitext(os.path.basename(callback_plugin._original_path))



            display.vvvvv("Attempting to use '%s' callback." % (callback_name))

            if callback_type == 'stdout':

                                                                           

                display.vv("Skipping callback '%s', as we already have a stdout callback." % (callback_name))

                continue

            elif callback_name == 'tree' and self._run_tree:

                                                                                         

                pass

            elif not self._run_additional_callbacks or (callback_needs_enabled and (

                                                                                                         

                    C.CALLBACKS_ENABLED is None or callback_name not in C.CALLBACKS_ENABLED)):

                                                                                                                          

                continue



            try:

                callback_obj = callback_plugin()

                                                                                                                             

                                                                                                                    

                if callback_obj:

                    callback_obj._init_callback_methods()

                    callback_obj.set_options()

                    self._callback_plugins.append(callback_obj)

                else:

                    display.warning("Skipping callback '%s', as it does not create a valid plugin instance." % callback_name)

                    continue

            except Exception as ex:

                display.error_as_warning(f"Failed to load callback plugin {callback_name!r}.", exception=ex)

                continue



    def run(self, play):

        



        self.load_callbacks()



        all_vars = self._variable_manager.get_vars(play=play)

        templar = TemplateEngine(loader=self._loader, variables=all_vars)



        new_play = play.copy()

        new_play.post_validate(templar)

        new_play.handlers = new_play.compile_roles_handlers() + new_play.handlers



        self.hostvars = HostVars(

            inventory=self._inventory,

            variable_manager=self._variable_manager,

            loader=self._loader,

        )



        play_context = PlayContext(new_play, self.passwords, self._connection_lockfile.fileno())



        for callback_plugin in self._callback_plugins:

            callback_plugin.set_play_context(play_context)



        self.send_callback('v2_playbook_on_play_start', new_play)



                            

        iterator = PlayIterator(

            inventory=self._inventory,

            play=new_play,

            play_context=play_context,

            variable_manager=self._variable_manager,

            all_vars=all_vars,

            start_at_done=self._start_at_done,

        )



                                                                                        

        self._initialize_processes(min(self._forks, iterator.batch_size))



                                                                 

        strategy = strategy_loader.get(new_play.strategy, self)

        if strategy is None:

            raise AnsibleError("Invalid play strategy specified: %s" % new_play.strategy, obj=play._ds)



                                                                             

                                                                             

                                                                               

                                                  

        for host_name in self._failed_hosts.keys():

            host = self._inventory.get_host(host_name)

            iterator.mark_host_failed(host)

        for host_name in self._unreachable_hosts.keys():

            iterator._play._removed_hosts.append(host_name)



        self.clear_failed_hosts()



                                                                             

                                                                            

                                                                       

        if context.CLIARGS.get('start_at_task') is not None and play_context.start_at_task is None:

            self._start_at_done = True



                                                                    

        try:

            play_return = strategy.run(iterator, play_context)

        finally:

            strategy.cleanup()

            self._cleanup_processes()



                                                                                  

        for host_name in iterator.get_failed_hosts():

            self._failed_hosts[host_name] = True



        if iterator.end_play:

            raise AnsibleEndPlay(play_return)



        return play_return



    def cleanup(self):

        display.debug("RUNNING CLEANUP")

        self.terminate()

        self._final_q.close()

        self._cleanup_processes()

                                                                  

                                                  

        sys.stdout.flush()

        sys.stderr.flush()



    def _cleanup_processes(self):

        if hasattr(self, '_workers'):

            for attempts_remaining in range(C.WORKER_SHUTDOWN_POLL_COUNT - 1, -1, -1):

                if not any(worker_prc and worker_prc.is_alive() for worker_prc in self._workers):

                    break



                if attempts_remaining:

                    time.sleep(C.WORKER_SHUTDOWN_POLL_DELAY)

                else:

                    display.warning('One or more worker processes are still running and will be terminated.')



            for worker_prc in self._workers:

                if worker_prc and worker_prc.is_alive():

                    try:

                        worker_prc.terminate()

                    except AttributeError:

                        pass



    def clear_failed_hosts(self) -> None:

        self._failed_hosts = dict()



    def get_inventory(self) -> InventoryData:

        return self._inventory



    def get_variable_manager(self) -> VariableManager:

        return self._variable_manager



    def get_loader(self) -> DataLoader:

        return self._loader



    def get_workers(self):

        return self._workers[:]



    def terminate(self) -> None:

        self._terminated = True



    def has_dead_workers(self) -> bool:



                                                              

                                                            



        defunct = False

        for x in self._workers:

            if getattr(x, 'exitcode', None):

                defunct = True

        return defunct



    @staticmethod

    def _first_arg_of_type[T](value_type: t.Type[T], args: t.Sequence) -> T | None:

        return next((arg for arg in args if isinstance(arg, value_type)), None)



    @lock_decorator(attr='_callback_lock')

    def send_callback(self, method_name, *args, **kwargs):

                                                                                         

        for callback_plugin in self._callback_plugins:

                                                                        

                                                      

            if callback_plugin.disabled:

                continue



                                                                                

                                                            

            if not callback_plugin.wants_implicit_tasks and (task_arg := self._first_arg_of_type(Task, args)) and task_arg.implicit:

                continue



            methods = []



            if method_name in callback_plugin._implemented_callback_methods:

                methods.append(getattr(callback_plugin, method_name))



            if 'v2_on_any' in callback_plugin._implemented_callback_methods:

                methods.append(getattr(callback_plugin, 'v2_on_any'))



            for method in methods:

                                   

                new_args = []



                for arg in args:

                                                   

                    if isinstance(arg, _RawTaskResult):

                        copied_tr = arg.as_callback_task_result()

                        new_args.append(copied_tr)

                                                                                                      

                        callback_plugin._current_task_result = copied_tr

                    else:

                        new_args.append(arg)



                with self._callback_dispatch_error_handler.handle(AnsibleCallbackError):

                    try:

                        method(*new_args, **kwargs)

                    except AssertionError:

                                                                           

                                                                                              

                        raise

                    except Exception as ex:

                        raise AnsibleCallbackError(f"Callback dispatch {method_name!r} failed for plugin {callback_plugin._load_name!r}.") from ex



            callback_plugin._current_task_result = None                                         

