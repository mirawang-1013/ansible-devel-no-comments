                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



DOCUMENTATION = """
    name: free
    short_description: Executes tasks without waiting for all hosts
    description:
        - Task execution is as fast as possible per batch as defined by C(serial) (default all).
          Ansible will not wait for other hosts to finish the current task before queuing more tasks for other hosts.
          All hosts are still attempted for the current task, but it prevents blocking new tasks for hosts that have already finished.
        - With the free strategy, unlike the default linear strategy, a host that is slow or stuck on a specific task
          won't hold up the rest of the hosts and tasks.
    version_added: "2.0"
    author: Ansible Core Team
"""



import time



from ansible import constants as C

from ansible.errors import AnsibleError, AnsibleParserError

from ansible.playbook.handler import Handler

from ansible.playbook.included_file import IncludedFile

from ansible.plugins.loader import action_loader

from ansible.plugins.strategy import StrategyBase

from ansible._internal._templating._engine import TemplateEngine

from ansible.utils.display import Display



display = Display()





class StrategyModule(StrategyBase):



                                                                                         

    ALLOW_BASE_THROTTLING = False



    def __init__(self, tqm):

        super(StrategyModule, self).__init__(tqm)

        self._host_pinned = False



    def run(self, iterator, play_context):

        



                                          

        last_host = 0



        result = self._tqm.RUN_OK



                                                            

        workers_free = len(self._workers)



        self._set_hosts_cache(iterator._play)



        if iterator._play.max_fail_percentage is not None:

            display.warning("Using max_fail_percentage with the free strategy is not supported, as tasks are executed independently on each host")



        work_to_do = True

        while work_to_do and not self._tqm._terminated:



            hosts_left = self.get_hosts_left(iterator)



            if len(hosts_left) == 0:

                self._tqm.send_callback('v2_playbook_on_no_hosts_remaining')

                result = False

                break



            work_to_do = False                                           

            starting_host = last_host                                                                                    



                                                               

            host_results = []

            meta_task_dummy_results_count = 0

            while True:

                host = hosts_left[last_host]

                display.debug("next free host: %s" % host)

                host_name = host.get_name()



                                                                       

                                                 

                (state, task) = iterator.get_next_task_for_host(host, peek=True)

                display.debug("free host state: %s" % state, host=host_name)

                display.debug("free host task: %s" % task, host=host_name)



                                                                                                               

                                                                                                             

                                   

                if (task or self._blocked_hosts.get(host_name, False)) and not self._tqm._unreachable_hosts.get(host_name, False):

                    display.debug("this host has work to do", host=host_name)

                                                                            

                                                      

                    work_to_do = True



                if not self._tqm._unreachable_hosts.get(host_name, False) and task:

                                                                                            

                    if not self._blocked_hosts.get(host_name, False):

                        display.debug("getting variables", host=host_name)

                        task_vars = self._variable_manager.get_vars(play=iterator._play, host=host, task=task,

                                                                    _hosts=self._hosts_cache,

                                                                    _hosts_all=self._hosts_cache_all)

                        self.add_tqm_variables(task_vars, play=iterator._play)

                        templar = TemplateEngine(loader=self._loader, variables=task_vars)

                        display.debug("done getting variables", host=host_name)



                        try:

                            throttle = int(templar.template(task.throttle))

                        except Exception as ex:

                            raise AnsibleError("Failed to convert the throttle value to an integer.", obj=task.throttle) from ex



                        if throttle > 0:

                            same_tasks = 0

                            for worker in self._workers:

                                if worker and worker.is_alive() and worker._task._uuid == task._uuid:

                                    same_tasks += 1



                            display.debug("task: %s, same_tasks: %d" % (task.get_name(), same_tasks))

                            if same_tasks >= throttle:

                                break



                                                                               

                        self._blocked_hosts[host_name] = True

                        iterator.set_state_for_host(host.name, state)

                        if isinstance(task, Handler):

                            task.remove_host(host)



                        try:

                            action = action_loader.get(task.action, class_only=True, collection_list=task.collections)

                        except KeyError:

                                                                                          

                                                         

                            action = None



                        task.post_validate_attribute("name", templar=templar)



                        run_once = templar.template(task.run_once) or action and getattr(action, 'BYPASS_HOST_LOOP', False)

                        if run_once:

                            if action and getattr(action, 'BYPASS_HOST_LOOP', False):

                                raise AnsibleError("The '%s' module bypasses the host loop, which is currently not supported in the free strategy "

                                                   "and would instead execute for every host in the inventory list." % task.action, obj=task._ds)

                            else:

                                display.warning("Using run_once with the free strategy is not currently supported. This task will still be "

                                                "executed for every host in the inventory list.")



                        if task.action in C._ACTION_META:

                            if self._host_pinned:

                                meta_task_dummy_results_count += 1

                                workers_free -= 1

                            self._execute_meta(task, play_context, iterator, target_host=host)

                            self._blocked_hosts[host_name] = False

                        else:

                                                                                                  

                            if not self._step or self._take_step(task, host_name):

                                if task.any_errors_fatal:

                                    display.warning("Using any_errors_fatal with the free strategy is not supported, "

                                                    "as tasks are executed independently on each host")

                                if isinstance(task, Handler):

                                    self._tqm.send_callback('v2_playbook_on_handler_task_start', task)

                                else:

                                    self._tqm.send_callback('v2_playbook_on_task_start', task, is_conditional=False)

                                self._queue_task(host, task, task_vars, play_context)

                                                                             

                                workers_free -= 1

                                del task_vars

                    else:

                        display.debug("%s is blocked, skipping for now" % host_name)



                                                                                               

                                                          

                if self._host_pinned and workers_free == 0 and work_to_do:

                    last_host = starting_host

                    break



                                                           

                                                             

                last_host += 1

                if last_host > len(hosts_left) - 1:

                    last_host = 0



                                                                     

                if last_host == starting_host:

                    break



            results = self._process_pending_results(iterator)

            host_results.extend(results)



                                                                 

            workers_free += len(results) + meta_task_dummy_results_count



            self.update_active_connections(results)



            included_files = IncludedFile.process_include_results(

                host_results,

                iterator=iterator,

                loader=self._loader,

                variable_manager=self._variable_manager

            )



            if len(included_files) > 0:

                all_blocks = dict((host, []) for host in hosts_left)

                failed_includes_hosts = set()

                for included_file in included_files:

                    display.debug("collecting new blocks for %s" % included_file)

                    is_handler = False

                    try:

                        if included_file._is_role:

                            new_ir = self._copy_included_file(included_file)



                            new_blocks, handler_blocks = new_ir.get_block_list(

                                play=iterator._play,

                                variable_manager=self._variable_manager,

                                loader=self._loader,

                            )

                        else:

                            is_handler = isinstance(included_file._task, Handler)

                            new_blocks = self._load_included_file(

                                included_file,

                                iterator=iterator,

                                is_handler=is_handler,

                                handle_stats_and_callbacks=False,

                            )



                                                                                                   

                                                                      

                        iterator.handlers = [h for b in iterator._play.handlers for h in b.block]

                    except AnsibleParserError:

                        raise

                    except AnsibleError as ex:

                                                                                                     

                        display.error(ex)

                        for r in included_file._results:

                            r._return_data['failed'] = True

                            r._return_data['reason'] = str(ex)

                            self._tqm._stats.increment('failures', r.host.name)

                            self._tqm.send_callback('v2_runner_on_failed', r)

                            failed_includes_hosts.add(r.host)

                        continue

                    else:

                                                                                      

                                                                                 

                        for host in included_file._hosts:

                            self._tqm._stats.increment('ok', host.name)

                        self._tqm.send_callback('v2_playbook_on_include', included_file)



                    for new_block in new_blocks:

                        if is_handler:

                            for task in new_block.block:

                                task.notified_hosts = included_file._hosts[:]

                            final_block = new_block

                        else:

                            task_vars = self._variable_manager.get_vars(

                                play=iterator._play,

                                task=new_block.get_first_parent_include(),

                                _hosts=self._hosts_cache,

                                _hosts_all=self._hosts_cache_all,

                            )

                            final_block = new_block.filter_tagged_tasks(task_vars)

                        for host in hosts_left:

                            if host in included_file._hosts:

                                all_blocks[host].append(final_block)

                    display.debug("done collecting new blocks for %s" % included_file)



                for host in failed_includes_hosts:

                    self._tqm._failed_hosts[host.name] = True

                    iterator.mark_host_failed(host)



                display.debug("adding all collected blocks from %d included file(s) to iterator" % len(included_files))

                for host in hosts_left:

                    iterator.add_tasks(host, all_blocks[host])

                display.debug("done adding collected blocks to iterator")



                                                 

            time.sleep(C.DEFAULT_INTERNAL_POLL_INTERVAL)



                                       

        results = self._wait_on_pending_results(iterator)



                                                                              

                                                                     

        return super(StrategyModule, self).run(iterator, play_context, result)

