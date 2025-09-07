                                    

                                                                                            



from __future__ import annotations



import os

import time

import typing as t



from ansible import constants as C

from ansible.errors import AnsibleActionFail

from ansible.executor.module_common import _apply_action_arg_defaults

from ansible.module_utils.parsing.convert_bool import boolean

from ansible.plugins.action import ActionBase

from ansible.utils.vars import merge_hash

from ansible._internal._errors import _error_utils





class ActionModule(ActionBase):



    _supports_check_mode = True



    def _get_module_args(self, fact_module: str, task_vars: dict[str, t.Any]) -> dict[str, t.Any]:



        mod_args = self._task.args.copy()



                                              

        if fact_module not in C._ACTION_SETUP:



                                                                                        

                                                              

            name = self._connection.ansible_name.removeprefix('ansible.netcommon.')



            if name not in ('network_cli', 'httpapi', 'netconf'):

                subset = mod_args.pop('gather_subset', None)

                if subset not in ('all', ['all'], None):

                    self._display.warning('Not passing subset(%s) to %s' % (subset, fact_module))



            timeout = mod_args.pop('gather_timeout', None)

            if timeout is not None:

                self._display.warning('Not passing timeout(%s) to %s' % (timeout, fact_module))



            fact_filter = mod_args.pop('filter', None)

            if fact_filter is not None:

                self._display.warning('Not passing filter(%s) to %s' % (fact_filter, fact_module))



                                                                                      

                                                                                              

        mod_args = dict((k, v) for k, v in mod_args.items() if v is not None)



                                

        resolved_fact_module = self._shared_loader_obj.module_loader.find_plugin_with_context(

            fact_module, collection_list=self._task.collections

        ).resolved_fqcn



        mod_args = _apply_action_arg_defaults(resolved_fact_module, self._task, mod_args, self._templar)



        return mod_args



    def _combine_task_result(self, result: dict[str, t.Any], task_result: dict[str, t.Any]) -> dict[str, t.Any]:

        

        filtered_res = {

            'ansible_facts': task_result.get('ansible_facts', {}),

            'warnings': task_result.get('warnings', []),

            'deprecations': task_result.get('deprecations', []),

        }



                                                                                                   

        return merge_hash(result, filtered_res, list_merge='append_rp')



    def _handle_smart(self, modules: list, task_vars: dict[str, t.Any]):

        



        if 'smart' not in modules:

            return



        modules.pop(modules.index('smart'))                                                       

        network_os = self._task.args.get('network_os', task_vars.get('ansible_network_os', task_vars.get('ansible_facts', {}).get('network_os')))



        if network_os:



            connection_map = C.config.get_config_value('CONNECTION_FACTS_MODULES', variables=task_vars)

            if network_os in connection_map:

                modules.append(connection_map[network_os])

            elif not modules:

                raise AnsibleActionFail(f"No fact modules available and we could not find a fact module for your network OS ({network_os}), "

                                        "try setting one via the `FACTS_MODULES` configuration.")



            if set(modules).intersection(set(C._ACTION_SETUP)):

                                                                                                      

                self._display.warning("Detected 'setup' module and a network OS is set, the output when running it will reflect 'localhost'"

                                      " and not the target when a networking connection plugin is used.")



        elif not set(modules).intersection(set(C._ACTION_SETUP)):

                                                                                     

            modules.append('ansible.legacy.setup')



    def run(self, tmp: t.Optional[str] = None, task_vars: t.Optional[dict[str, t.Any]] = None) -> dict[str, t.Any]:



        result = super(ActionModule, self).run(tmp, task_vars)

        result['ansible_facts'] = {}



                                                                  

        modules = list(C.config.get_config_value('FACTS_MODULES', variables=task_vars))

        self._handle_smart(modules, task_vars)



        parallel = task_vars.pop('ansible_facts_parallel', self._task.args.pop('parallel', None))



        failed = {}

        skipped = {}



        if parallel is None:

            if len(modules) > 1:

                parallel = True

            else:

                parallel = False

        else:

            parallel = boolean(parallel)



        timeout = self._task.args.get('gather_timeout', None)

        async_val = self._task.async_val



        if not parallel:

                                          

            for fact_module in modules:

                                                          

                mod_args = self._get_module_args(fact_module, task_vars)

                                                                                                                   

                res = self._execute_module(module_name=fact_module, module_args=mod_args, task_vars=task_vars, wrap_async=False)

                if res.get('failed', False):

                    failed[fact_module] = res

                elif res.get('skipped', False):

                    skipped[fact_module] = res

                else:

                    result = self._combine_task_result(result, res)



            self._remove_tmp_path(self._connection._shell.tmpdir)

        else:

                                       

            jobs = {}



            for fact_module in modules:

                mod_args = self._get_module_args(fact_module, task_vars)



                                                                                                                                       

                                                                                                                                                           

                if timeout and 'gather_timeout' not in mod_args:

                    self._task.async_val = int(timeout)

                elif async_val != 0:

                    self._task.async_val = async_val

                else:

                    self._task.async_val = 0



                self._display.vvvv("Running %s" % fact_module)

                jobs[fact_module] = (self._execute_module(module_name=fact_module, module_args=mod_args, task_vars=task_vars, wrap_async=True))



            while jobs:

                for module in jobs:

                    poll_args = {'jid': jobs[module]['ansible_job_id'], '_async_dir': os.path.dirname(jobs[module]['results_file'])}

                    res = self._execute_module(module_name='ansible.legacy.async_status', module_args=poll_args, task_vars=task_vars, wrap_async=False)

                    if res.get('finished', False):

                        if res.get('failed', False):

                            failed[module] = res

                        elif res.get('skipped', False):

                            skipped[module] = res

                        else:

                            result = self._combine_task_result(result, res)

                        del jobs[module]

                        break

                    else:

                        time.sleep(0.1)

                else:

                    time.sleep(0.5)



                                           

        if self._task.async_val != async_val:

            self._task.async_val = async_val



        if skipped:

            result['msg'] = f"The following modules were skipped: {', '.join(skipped.keys())}."

            result['skipped_modules'] = skipped

            if len(skipped) == len(modules):

                result['skipped'] = True



        if failed:

            result['failed_modules'] = failed



            result.update(_error_utils.result_dict_from_captured_errors(

                msg=f"The following modules failed to execute: {', '.join(failed.keys())}.",

                errors=[r['exception'] for r in failed.values()],

            ))



                                           

        result['ansible_facts']['_ansible_facts_gathered'] = True



                                                                         

        result['_ansible_verbose_override'] = True



        return result

