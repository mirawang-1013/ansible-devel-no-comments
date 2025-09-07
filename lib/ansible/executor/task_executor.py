                                                          

                          

                                                                                            

from __future__ import annotations



import os

import time

import json

import pathlib

import subprocess

import sys



import traceback

import typing as t



from ansible import constants as C

from ansible.cli import scripts

from ansible.errors import (

    AnsibleError, AnsibleParserError, AnsibleUndefinedVariable, AnsibleTaskError,

    AnsibleValueOmittedError,

)

from ansible.executor.task_result import _RawTaskResult, _SUB_PRESERVE

from ansible._internal._datatag import _utils

from ansible.module_utils._internal import _messages

from ansible.module_utils.datatag import native_type_name, deprecator_from_collection_name

from ansible._internal._datatag._tags import TrustedAsTemplate

from ansible.module_utils.parsing.convert_bool import boolean

from ansible.module_utils.common.text.converters import to_text, to_native

from ansible.module_utils.connection import write_to_stream

from ansible.playbook.task import Task

from ansible.plugins import get_plugin_class

from ansible.plugins.loader import become_loader, cliconf_loader, connection_loader, httpapi_loader, netconf_loader, terminal_loader

from ansible._internal._templating._jinja_plugins import _invoke_lookup, _DirectCall

from ansible._internal._templating._engine import TemplateEngine

from ansible.template import Templar

from ansible.utils.collection_loader import AnsibleCollectionConfig

from ansible.utils.display import Display, _DeferredWarningContext

from ansible.utils.vars import combine_vars

from ansible.vars.clean import namespace_facts, clean_facts

from ansible.vars.manager import _deprecate_top_level_fact

from ansible._internal._errors import _captured, _task_timeout, _error_utils



if t.TYPE_CHECKING:

    from ansible.executor.task_queue_manager import FinalQueue



display = Display()





RETURN_VARS = [x for x in C.MAGIC_VARIABLE_MAPPING.items() if 'become' not in x and '_pass' not in x]

_INJECT_FACTS, _INJECT_FACTS_ORIGIN = C.config.get_config_value_and_origin('INJECT_FACTS_AS_VARS')



__all__ = ['TaskExecutor']





class TaskExecutor:



    



    def __init__(self, host, task: Task, job_vars, play_context, loader, shared_loader_obj, final_q: FinalQueue, variable_manager):

        self._host = host

        self._task = task

        self._job_vars = job_vars

        self._play_context = play_context

        self._loader = loader

        self._shared_loader_obj = shared_loader_obj

        self._connection = None

        self._final_q = final_q

        self._variable_manager = variable_manager

        self._loop_eval_error = None

        self._task_templar = TemplateEngine(loader=self._loader, variables=self._job_vars)



        self._task.squash()



    def run(self):

        



        display.debug("in run() - task %s" % self._task._uuid)



        try:

            try:

                items = self._get_loop_items()

            except AnsibleUndefinedVariable as e:

                                                          

                items = None

                self._loop_eval_error = e



            if items is not None:

                if len(items) > 0:

                    item_results = self._run_loop(items)



                                                    

                    res = dict(results=item_results)



                                                                                                                             

                    res['skipped'] = True

                    for item in item_results:

                        if item.get('_ansible_no_log'):

                            res.update(_ansible_no_log=True)                                                                              



                        if 'changed' in item and item['changed'] and not res.get('changed'):

                            res['changed'] = True

                        if res['skipped'] and ('skipped' not in item or ('skipped' in item and not item['skipped'])):

                            res['skipped'] = False

                                                                                                      

                        if 'failed' in item and item['failed']:

                            item_ignore = item.pop('_ansible_ignore_errors')

                            if not res.get('failed'):

                                res['failed'] = True

                                res['msg'] = 'One or more items failed'

                                self._task.ignore_errors = item_ignore

                            elif self._task.ignore_errors and not item_ignore:

                                self._task.ignore_errors = item_ignore

                        if 'unreachable' in item and item['unreachable']:

                            item_ignore_unreachable = item.pop('_ansible_ignore_unreachable')

                            if not res.get('unreachable'):

                                res['unreachable'] = True

                                self._task.ignore_unreachable = item_ignore_unreachable

                            elif self._task.ignore_unreachable and not item_ignore_unreachable:

                                self._task.ignore_unreachable = item_ignore_unreachable



                                                    

                        for array in ['warnings', 'deprecations']:

                            if array in item and item[array]:

                                if array not in res:

                                    res[array] = []

                                if not isinstance(item[array], list):

                                    item[array] = [item[array]]

                                res[array] = res[array] + item[array]

                                del item[array]



                                                                                                  

                    if not res.get('failed', False):

                        res['msg'] = 'All items completed'

                    if res['skipped']:

                        res['msg'] = 'All items skipped'

                else:

                    res = dict(changed=False, skipped=True, skipped_reason='No items in the list', results=[])

            else:

                display.debug("calling self._execute()")

                res = self._execute(self._task_templar, self._job_vars)

                display.debug("_execute() done")



                                                                         

            if 'changed' not in res:

                res['changed'] = False



            return res

        except Exception as ex:

            result = _error_utils.result_dict_from_exception(ex)



            self._task.update_result_no_log(self._task_templar, result)



            if not isinstance(ex, AnsibleError):

                result.update(msg=f'Unexpected failure during task execution: {result["msg"]}')



            return result

        finally:

            try:

                self._connection.close()

            except AttributeError:

                pass

            except Exception as e:

                display.debug(u"error closing connection: %s" % to_text(e))



    def _get_loop_items(self) -> list[t.Any] | None:

        



                                                                 

        self._job_vars['ansible_search_path'] = self._task.get_search_path()



                                                                                            

        if self._loader.get_basedir() not in self._job_vars['ansible_search_path']:

            self._job_vars['ansible_search_path'].append(self._loader.get_basedir())



        items = None

        if self._task.loop_with:

            templar = self._task_templar

            terms = self._task.loop



            if isinstance(terms, str):

                terms = templar.resolve_to_container(_utils.str_problematic_strip(terms))



            if not isinstance(terms, list):

                terms = [terms]



            @_DirectCall.mark

            def invoke_lookup() -> t.Any:

                

                return _invoke_lookup(

                    plugin_name=self._task.loop_with,

                    lookup_terms=terms,

                    lookup_kwargs=dict(wantlist=True),

                    invoked_as_with=True,

                )



                                                                                                                                               

                                                                                                         

            items = templar.evaluate_expression(expression=TrustedAsTemplate().tag("invoke_lookup()"), local_variables=dict(invoke_lookup=invoke_lookup))



        elif self._task.loop is not None:

            items = self._task_templar.template(self._task.loop)



            if not isinstance(items, list):

                raise AnsibleError(

                    f"The `loop` value must resolve to a 'list', not {native_type_name(items)!r}.",

                    help_text="Provide a list of items/templates, or a template resolving to a list.",

                    obj=self._task.loop,

                )



        return items



    def _run_loop(self, items: list[t.Any]) -> list[dict[str, t.Any]]:

        

        task_vars = self._job_vars

        templar = TemplateEngine(loader=self._loader, variables=task_vars)



        self._task.loop_control.post_validate(templar=templar)



        loop_var = self._task.loop_control.loop_var

        index_var = self._task.loop_control.index_var

        loop_pause = self._task.loop_control.pause

        extended = self._task.loop_control.extended

        extended_allitems = self._task.loop_control.extended_allitems



                                       

        label = self._task.loop_control.label or templar.variable_name_as_template(loop_var)



        if loop_var in task_vars:

            display.warning(

                msg=f"The loop variable {loop_var!r} is already in use.",

                help_text="You should set the `loop_var` value in the `loop_control` option for the task "

                          "to something else to avoid variable collisions and unexpected behavior.",

                obj=loop_var,

            )



        ran_once = False

        task_fields = None

        items_len = len(items)

        results = []

        for item_index, item in enumerate(items):

            task_vars['ansible_loop_var'] = loop_var



            task_vars[loop_var] = item

            if index_var:

                task_vars['ansible_index_var'] = index_var

                task_vars[index_var] = item_index



            if extended:

                task_vars['ansible_loop'] = {

                    'index': item_index + 1,

                    'index0': item_index,

                    'first': item_index == 0,

                    'last': item_index + 1 == items_len,

                    'length': items_len,

                    'revindex': items_len - item_index,

                    'revindex0': items_len - item_index - 1,

                }

                if extended_allitems:

                    task_vars['ansible_loop']['allitems'] = items

                try:

                    task_vars['ansible_loop']['nextitem'] = items[item_index + 1]

                except IndexError:

                    pass

                if item_index - 1 >= 0:

                    task_vars['ansible_loop']['previtem'] = items[item_index - 1]



                                                                    

            templar.available_variables = task_vars



                                           

            if loop_pause and ran_once:

                time.sleep(loop_pause)

            else:

                ran_once = True



            try:

                tmp_task: Task = self._task.copy(exclude_parent=True, exclude_tasks=True)

                tmp_task._parent = self._task._parent

                tmp_play_context = self._play_context.copy()

            except AnsibleParserError as e:

                results.append(dict(failed=True, msg=to_text(e)))

                continue



                                                                               

                                                                                 

                                                                                                       

            (self._task, tmp_task) = (tmp_task, self._task)

            (self._play_context, tmp_play_context) = (tmp_play_context, self._play_context)



            res = self._execute(templar=templar, variables=task_vars)



            if self._task.register:

                                                                                       

                                                                 

                                                                                                    

                task_vars[self._task.register] = res



            task_fields = self._task.dump_attrs()

            (self._task, tmp_task) = (tmp_task, self._task)

            (self._play_context, tmp_play_context) = (tmp_play_context, self._play_context)



                                                                             

                                    

            res[loop_var] = item

            res['ansible_loop_var'] = loop_var

            if index_var:

                res[index_var] = item_index

                res['ansible_index_var'] = index_var

            if extended:

                res['ansible_loop'] = task_vars['ansible_loop']



            res['_ansible_item_result'] = True

            res['_ansible_ignore_errors'] = task_fields.get('ignore_errors')

            res['_ansible_ignore_unreachable'] = task_fields.get('ignore_unreachable')



                                                                                               

            try:

                res['_ansible_item_label'] = templar.template(label)

            except AnsibleUndefinedVariable as e:

                res.update({

                    'failed': True,

                    'msg': 'Failed to template loop_control.label: %s' % to_text(e)

                })



                                                                                              

            if self._connection and not isinstance(self._connection, str):

                task_fields['connection'] = getattr(self._connection, 'ansible_name')



            tr = _RawTaskResult(

                host=self._host,

                task=self._task,

                return_data=res,

                task_fields=task_fields,

            )



                                                                                          

            if tr.is_failed() or tr.is_unreachable():

                self._final_q.send_callback('v2_runner_item_on_failed', tr)

            elif tr.is_skipped():

                self._final_q.send_callback('v2_runner_item_on_skipped', tr)

            else:

                if getattr(self._task, 'diff', False):

                    self._final_q.send_callback('v2_on_file_diff', tr)

                if self._task.action not in C._ACTION_INVENTORY_TASKS:

                    self._final_q.send_callback('v2_runner_item_on_ok', tr)



            results.append(res)



                                                         

            if self._task.loop_control and self._task.loop_control.break_when:

                break_when = self._task.loop_control.get_validated_value(

                    'break_when',

                    self._task.loop_control.fattributes.get('break_when'),

                    self._task.loop_control.break_when,

                    templar,

                )



                if self._task._resolve_conditional(break_when, task_vars):

                                                          

                    del task_vars[loop_var]

                    break



                                                           

            del task_vars[loop_var]



                                                                            

            if self._connection:

                clear_plugins = {

                    'connection': self._connection._load_name,

                    'shell': self._connection._shell._load_name

                }

                if self._connection.become:

                    clear_plugins['become'] = self._connection.become._load_name



                for plugin_type, plugin_name in clear_plugins.items():

                    for var in C.config.get_plugin_vars(plugin_type, plugin_name):

                        if var in task_vars and var not in self._job_vars:

                            del task_vars[var]



                                                                                     

                                                                                                                                    

        self._task.run_once = task_fields.get('run_once')

        self._task.action = task_fields.get('action')



        return results



    def _calculate_delegate_to(self, templar, variables):

        

        delegated_vars, delegated_host_name = self._variable_manager.get_delegated_vars_and_hostname(templar, self._task, variables)

                                                                        

                                                                                      

                                            



        self._task.delegate_to = delegated_host_name                                                                        

        variables.update(delegated_vars)



    def _execute(self, templar: TemplateEngine, variables: dict[str, t.Any]) -> dict[str, t.Any]:

        result: dict[str, t.Any]



        with _DeferredWarningContext(variables=variables) as warning_ctx:

            try:

                                                                                                                                     

                result = self._execute_internal(templar, variables)

                self._apply_task_result_compat(result, warning_ctx)

                _captured.AnsibleActionCapturedError.maybe_raise_on_result(result)

            except (Exception, _task_timeout.TaskTimeoutError) as ex:                                     

                try:

                    raise AnsibleTaskError(obj=self._task.get_ds()) from ex

                except AnsibleTaskError as atex:

                    result = _error_utils.result_dict_from_exception(atex, accept_result_contribution=True)

                    result.setdefault('changed', False)



            self._task.update_result_no_log(templar, result)



                                                                                                                                         

                                                                                                                                                

                                                                     



        result.pop('warnings', None)

        result.pop('deprecations', None)



        if warnings := warning_ctx.get_warnings():

            result.update(warnings=warnings)



        if deprecation_warnings := warning_ctx.get_deprecation_warnings():

            result.update(deprecations=deprecation_warnings)



        return result



    def _execute_internal(self, templar: TemplateEngine, variables: dict[str, t.Any]) -> dict[str, t.Any]:

        



        self._calculate_delegate_to(templar, variables)



        context_validation_error = None



                                              

        tempvars = variables.copy()



        try:

                                                                                                          

                                                                                                                             

                                                                                                           



                                                                        

                                                                       

                                                       

            self._play_context = self._play_context.set_task_and_variable_override(task=self._task, variables=variables, templar=templar)



                                                                                    

                                                                                   

            self._play_context.post_validate(templar=templar)



                                                                                   

                                                                             

            if not self._play_context.remote_addr:

                self._play_context.remote_addr = self._host.address



                                                                                     

            self._play_context.update_vars(tempvars)



        except AnsibleError as e:

                                                                        

                                                                       

            context_validation_error = e



                                                                                     

                                                                                      

                                                                                     

                                                                                   

        try:

            if not self._task._resolve_conditional(self._task.when, tempvars, result_context=(rc := t.cast(dict[str, t.Any], {}))):

                return dict(changed=False, skipped=True, skip_reason='Conditional result was False') | rc

        except AnsibleError as e:

                                         

            if self._loop_eval_error is not None:

                                                                           

                                                          

                display.v(to_text(e))

                raise self._loop_eval_error                                    

            raise



                                                                                                                      

        if self._loop_eval_error is not None:

            raise self._loop_eval_error                                    



                                                                                                                       

                                                                                                                          



                                                                                                                           

        if context_validation_error is not None:

            raiseit = True

            if self._task.delegate_to:

                if isinstance(context_validation_error, AnsibleParserError):

                                                               

                    if isinstance(context_validation_error.__cause__, AnsibleUndefinedVariable):

                        raiseit = False

                elif isinstance(context_validation_error, AnsibleUndefinedVariable):

                                                                                                                

                    raiseit = False

            if raiseit:

                raise context_validation_error                                    



                                                                   

        templar.available_variables = tempvars



                                                                                              

        self._task.post_validate(templar=templar)



                                                                                      

                                                                 

        if self._task.action in C._ACTION_INCLUDE_TASKS:

            include_args = self._task.args.copy()

            include_file = include_args.pop('_raw_params', None)

            if not include_file:

                return dict(failed=True, msg="No include file was specified to the include")



            return dict(include=include_file, include_args=include_args)



                                                                                                                                              

        elif self._task.action in C._ACTION_INCLUDE_ROLE:

            include_args = self._task.args.copy()

            return dict(include_args=include_args)



                                                                                                        

                                                      

        del tempvars



                                                                      

        if self._task.delegate_to:

                                                                                                     

            cvars = variables.get('ansible_delegated_vars', {}).get(self._task.delegate_to, {})

        else:

                                       

            cvars = variables



        templar.available_variables = cvars



                                                                                 

        if cvars.get('ansible_connection') is not None:

            current_connection = templar.template(cvars['ansible_connection'])

        else:

            current_connection = self._task.connection



                                                               

        if (not self._connection or

                not getattr(self._connection, 'connected', False) or

                not self._connection.matches_name([current_connection]) or

                                                                                           

                                                                          

                self._play_context.remote_addr != self._connection._play_context.remote_addr):

            self._connection = self._get_connection(cvars, templar, current_connection)

        else:

                                                                                     

                                                                                     

            self._connection._play_context = self._play_context

            self._set_become_plugin(cvars, templar, self._connection)



        plugin_vars = self._set_connection_options(cvars, templar)



                                                                             

                                            

        vars_copy = variables.copy()

                                                                     

        self._connection.update_vars(vars_copy)

        templar.available_variables = vars_copy



                                                                           

                                                                                        

        self._connection._play_context = self._play_context.set_task_and_variable_override(task=self._task, variables=vars_copy, templar=templar)



                                                                                                                                                      

                                                                                                             

        if 'ansible_python_interpreter' not in cvars and 'ansible_network_os' in cvars and getattr(self._connection, '_remote_is_local', False):

                                                 

            cvars['ansible_python_interpreter'] = sys.executable



                     

        self._handler, _module_context = self._get_action_handler_with_module_context(templar=templar)



        retries = 1                                                                 

        if self._task.retries is not None:

            retries += max(0, self._task.retries)

        elif self._task.until:

            retries += 3                                                                               



        delay = self._task.delay

        if delay < 0:

            delay = 1



        display.debug("starting attempt loop")

        result = None

        for attempt in range(1, retries + 1):

            display.debug("running the handler")

            try:

                with _task_timeout.TaskTimeoutError.alarm_timeout(self._task.timeout):

                    result = self._handler.run(task_vars=vars_copy)

            finally:

                self._handler.cleanup()

            display.debug("handler run complete")



                                                                                    

                                                                                

            if self._task.register:

                vars_copy[self._task.register] = result



            if self._task.async_val > 0:

                if self._task.poll > 0 and not result.get('skipped') and not result.get('failed'):

                    result = self._poll_async_result(result=result, templar=templar, task_vars=vars_copy)

                    if result.get('failed'):

                        self._final_q.send_callback(

                            'v2_runner_on_async_failed',

                            _RawTaskResult(

                                host=self._host,

                                task=self._task,

                                return_data=result,

                                task_fields=self._task.dump_attrs(),

                            ),

                        )

                    else:

                        self._final_q.send_callback(

                            'v2_runner_on_async_ok',

                            _RawTaskResult(

                                host=self._host,

                                task=self._task,

                                return_data=result,

                                task_fields=self._task.dump_attrs(),

                            ),

                        )



            if 'ansible_facts' in result and self._task.action not in C._ACTION_DEBUG:

                if self._task.action in C._ACTION_WITH_CLEAN_FACTS:

                    if self._task.delegate_to and self._task.delegate_facts:

                        if '_ansible_delegated_vars' in vars_copy:

                            vars_copy['_ansible_delegated_vars'].update(result['ansible_facts'])

                        else:

                            vars_copy['_ansible_delegated_vars'] = result['ansible_facts']

                    else:

                        vars_copy.update(result['ansible_facts'])

                else:

                                                                                                          

                    af = result['ansible_facts']

                    vars_copy['ansible_facts'] = combine_vars(vars_copy.get('ansible_facts', {}), namespace_facts(af))

                    if _INJECT_FACTS:

                        if _INJECT_FACTS_ORIGIN == 'default':

                            cleaned_toplevel = {k: _deprecate_top_level_fact(v) for k, v in clean_facts(af).items()}

                        else:

                            cleaned_toplevel = clean_facts(af)

                        vars_copy.update(cleaned_toplevel)



                                                        

            if 'failed' not in result:

                                                                                                    

                if 'rc' in result and result['rc'] not in [0, "0"]:

                    result['failed'] = True

                else:

                    result['failed'] = False



                                                                                                 

            if retries > 1:

                result['attempts'] = attempt



                                                         

            if 'changed' not in result:

                result['changed'] = False



                                                                                       

                                                                                

                                                                                   

                                  

            if self._task.register:

                vars_copy[self._task.register] = result



                                                                                   

                                    

            if 'skipped' not in result:

                condname = 'changed'



                                                                                                                                                            

                                                                                                                                                               

                                                             

                                                                                                                                                   

                                                                                                                                                         

                                                                                                                                                            

                                                                                                                        

                                                                                                                                                                



                try:

                    if self._task.changed_when is not None and self._task.changed_when:

                        result['changed'] = self._task._resolve_conditional(self._task.changed_when, vars_copy)



                    condname = 'failed'



                    if self._task.failed_when:

                        is_failed = result['failed_when_result'] = result['failed'] = self._task._resolve_conditional(self._task.failed_when, vars_copy)



                        if not is_failed and (suppressed_exception := result.pop('exception', None)):

                            result['failed_when_suppressed_exception'] = suppressed_exception



                except AnsibleError as e:

                    result['failed'] = True

                    result['%s_when_result' % condname] = to_text(e)



            if retries > 1:

                if self._task._resolve_conditional(self._task.until or [not result['failed']], vars_copy):

                    break

                else:

                                                                                         

                    if attempt < retries:

                        result['_ansible_retry'] = True

                        result['retries'] = retries

                        display.debug('Retrying task, attempt %d of %d' % (attempt, retries))

                        self._final_q.send_callback(

                            'v2_runner_retry',

                            _RawTaskResult(

                                host=self._host,

                                task=self._task,

                                return_data=result,

                                task_fields=self._task.dump_attrs()

                            ),

                        )

                        time.sleep(delay)

                        self._handler = self._get_action_handler(templar=templar)

        else:

            if retries > 1:

                                                                      

                result['attempts'] = retries - 1

                result['failed'] = True



                                                                              

                                                          

        if self._task.register:

            variables[self._task.register] = result



        if 'ansible_facts' in result and self._task.action not in C._ACTION_DEBUG:

            if self._task.action in C._ACTION_WITH_CLEAN_FACTS:

                variables.update(result['ansible_facts'])

            else:

                                                                                                      

                af = result['ansible_facts']

                variables['ansible_facts'] = combine_vars(variables.get('ansible_facts', {}), namespace_facts(af))

                if _INJECT_FACTS:

                    if _INJECT_FACTS_ORIGIN == 'default':

                                                                                                            

                                                                                                    

                        cleaned_toplevel = {k: _deprecate_top_level_fact(v) for k, v in clean_facts(af).items()}

                    else:

                        cleaned_toplevel = clean_facts(af)

                    variables.update(cleaned_toplevel)



                                                                             

                                                                           

                                                              

        if self._task.notify is not None:

            result['_ansible_notify'] = self._task.notify



                                                                        

                                                                         

                                                              

        if self._task.delegate_to:

            result["_ansible_delegated_vars"] = {

                "ansible_delegated_host": self._task.delegate_to,

                "ansible_connection": current_connection,

            }



                                                                                   

            for k in plugin_vars:

                if k not in _SUB_PRESERVE["_ansible_delegated_vars"]:

                    continue



                for o in C.config.get_plugin_options_from_var("connection", current_connection, k):

                    result["_ansible_delegated_vars"][k] = self._connection.get_option(o)



                    

        display.debug("attempt loop complete, returning result")

        return result



    @staticmethod

    def _apply_task_result_compat(result: dict[str, t.Any], warning_ctx: _DeferredWarningContext) -> None:

        

        if warnings := result.get('warnings'):

            if isinstance(warnings, list):

                for warning in warnings:

                    if not isinstance(warning, _messages.WarningSummary):

                                                                     

                        warning = _messages.WarningSummary(

                            event=_messages.Event(

                                msg=str(warning),

                            ),

                        )



                    warning_ctx.capture(warning)

            else:

                display.warning(f"Task result `warnings` was {type(warnings)} instead of {list}.")



        if deprecations := result.get('deprecations'):

            if isinstance(deprecations, list):

                for deprecation in deprecations:

                    if not isinstance(deprecation, _messages.DeprecationSummary):

                                                                        

                        try:

                            if (collection_name := deprecation.pop('collection_name', ...)) is not ...:

                                                                                                                                  

                                                                                                                                                               

                                                                                                                                              

                                deprecation.update(deprecator=deprecator_from_collection_name(collection_name))



                            deprecation = _messages.DeprecationSummary(

                                event=_messages.Event(

                                    msg=deprecation.pop('msg'),

                                ),

                                **deprecation,

                            )

                        except Exception as ex:

                            display.error_as_warning("Task result `deprecations` contained an invalid item.", exception=ex)



                    warning_ctx.capture(deprecation)

            else:

                display.warning(f"Task result `deprecations` was {type(deprecations)} instead of {list}.")



    def _poll_async_result(self, result, templar, task_vars=None):

        



        if task_vars is None:

            task_vars = self._job_vars



        async_jid = result.get('ansible_job_id')

        if async_jid is None:

            return dict(failed=True, msg="No job id was returned by the async task")



                                                                          

                                                                             

                                       



        async_task = Task.load(dict(

            action='async_status',

            args={'jid': async_jid},

            check_mode=self._task.check_mode,

            environment=self._task.environment,

        ))



                                                                                                          

                                                                              

                                                                             

                                   

        async_handler = self._shared_loader_obj.action_loader.get(

            'ansible.legacy.async_status',

            task=async_task,

            connection=self._connection,

            play_context=self._play_context,

            loader=self._loader,

            templar=Templar._from_template_engine(templar),

            shared_loader_obj=self._shared_loader_obj,

        )



        time_left = self._task.async_val

        while time_left > 0:

            time.sleep(self._task.poll)



            try:

                async_result = async_handler.run(task_vars=task_vars)

                                                                           

                                                                          

                                                                              

                                                                                  

                                              

                if (async_result.get('finished', False) or

                   (async_result.get('failed', False) and async_result.get('_ansible_parsed', False)) or

                   async_result.get('skipped', False)):

                    break

            except Exception as e:

                                                                                                                          

                                                                                   

                                                                                                     

                display.vvvv("Exception during async poll, retrying... (%s)" % to_text(e))

                display.debug("Async poll exception was:\n%s" % to_text(traceback.format_exc()))

                try:

                    async_handler._connection.reset()

                except AttributeError:

                    pass



                                                                                          

                time_left -= self._task.poll

                if time_left <= 0:

                    raise

            else:

                time_left -= self._task.poll

                self._final_q.send_callback(

                    'v2_runner_on_async_poll',

                    _RawTaskResult(

                        host=self._host,

                        task=async_task,

                        return_data=async_result,

                        task_fields=async_task.dump_attrs(),

                    ),

                )



        if not async_result.get('finished', False):

            if async_result.get('_ansible_parsed'):

                return dict(failed=True, msg="async task did not complete within the requested time - %ss" % self._task.async_val, async_result=async_result)

            else:

                return dict(failed=True, msg="async task produced unparsable results", async_result=async_result)

        else:

                                                                             

                                      

            cleanup_task = Task.load(

                {

                    'async_status': {

                        'jid': async_jid,

                        'mode': 'cleanup',

                    },

                    'check_mode': self._task.check_mode,

                    'environment': self._task.environment,

                }

            )

            cleanup_handler = self._shared_loader_obj.action_loader.get(

                'ansible.legacy.async_status',

                task=cleanup_task,

                connection=self._connection,

                play_context=self._play_context,

                loader=self._loader,

                templar=Templar._from_template_engine(templar),

                shared_loader_obj=self._shared_loader_obj,

            )

            cleanup_handler.run(task_vars=task_vars)

            cleanup_handler.cleanup(force=True)

            async_handler.cleanup(force=True)

            return async_result



    def _get_become(self, name):

        become = become_loader.get(name)

        if not become:

            raise AnsibleError("Invalid become method specified, could not find matching plugin: '%s'. "

                               "Use `ansible-doc -t become -l` to list available plugins." % name)

        return become



    def _get_connection(self, cvars, templar, current_connection):

        



        self._play_context.connection = current_connection



                                                                           

                                                                               

                                                                               

        conn_type = self._play_context.connection



        connection, plugin_load_context = self._shared_loader_obj.connection_loader.get_with_context(

            conn_type,

            self._play_context,

            new_stdin=None,                                                                                               

            task_uuid=self._task._uuid,

            ansible_playbook_pid=to_text(os.getppid())

        )



        if not connection:

            raise AnsibleError("the connection plugin '%s' was not found" % conn_type)



        self._set_become_plugin(cvars, templar, connection)



                                                                       

        self._play_context.set_attributes_from_plugin(connection)



        return connection



    def _set_become_plugin(self, cvars, templar, connection):

                                      

        if cvars.get('ansible_become') is not None:

            become = boolean(templar.template(cvars['ansible_become']))

        else:

            become = self._task.become



        if become:

            if cvars.get('ansible_become_method'):

                become_plugin = self._get_become(templar.template(cvars['ansible_become_method']))

            else:

                become_plugin = self._get_become(self._task.become_method)



        else:

                                                                                                    

                                                             

            become_plugin = None



        try:

            connection.set_become_plugin(become_plugin)

        except AttributeError:

                                                                             

            pass



        if become_plugin:

            if getattr(connection.become, 'require_tty', False) and not getattr(connection, 'has_tty', False):

                raise AnsibleError(

                    "The '%s' connection does not provide a TTY which is required for the selected "

                    "become plugin: %s." % (connection._load_name, become_plugin.name)

                )



                                                                                       

                                                                                  

                                        

            self._play_context.set_become_plugin(become_plugin.name)



    def _set_plugin_options(self, plugin_type, variables, templar, task_keys):

        try:

            plugin = getattr(self._connection, '_%s' % plugin_type)

        except AttributeError:

                                                                           

            plugin = getattr(self._connection, plugin_type)



                                                                        

                                                                

        if plugin_type == "ssh_type_conn":

            plugin_type = "connection"

        option_vars = C.config.get_plugin_vars(plugin_type, plugin._load_name)

        options = {}

        for k in option_vars:

            if k in variables:

                try:

                    options[k] = templar.template(variables[k])

                except AnsibleValueOmittedError:

                    pass



                                   

        plugin.set_options(task_keys=task_keys, var_options=options)



        return option_vars



    def _set_connection_options(self, variables, templar):



                                                       

        varnames = []



                                                  

        option_vars = C.config.get_plugin_vars('connection', self._connection._load_name)

        varnames.extend(option_vars)



        task_keys = self._task.dump_attrs()



                                                                                         

                                                                              

        task_keys['timeout'] = self._play_context.timeout



        if self._play_context.password:

                                                                              

                                                                               

                                                                                

                                                                       

            task_keys['password'] = self._play_context.password



                                                                 

        del task_keys['retries']



                                                                                      

        var_options = self._connection._resolve_option_variables(variables, templar)

        self._connection.set_options(task_keys=task_keys, var_options=var_options)

        varnames.extend(self._set_plugin_options('shell', variables, templar, task_keys))



        if self._connection.become is not None:

            if self._play_context.become_pass:

                                                                                                

                                                                                                         

                                                                            

                                                                         

                task_keys['become_pass'] = self._play_context.become_pass



            varnames.extend(self._set_plugin_options('become', variables, templar, task_keys))



                                   

            for option in ('become_user', 'become_flags', 'become_exe', 'become_pass'):

                try:

                    setattr(self._play_context, option, self._connection.become.get_option(option))

                except KeyError:

                    pass                                             

            self._play_context.prompt = self._connection.become.prompt



                                                                         

        sub = getattr(self._connection, '_sub_plugin', None)

        if sub and sub.get('type') != 'external':

            plugin_type = get_plugin_class(sub.get("obj"))

            varnames.extend(self._set_plugin_options(plugin_type, variables, templar, task_keys))

        sub_conn = getattr(self._connection, 'ssh_type_conn', None)

        if sub_conn is not None:

            varnames.extend(self._set_plugin_options("ssh_type_conn", variables, templar, task_keys))



        return varnames



    def _get_action_handler(self, templar):

        

        return self._get_action_handler_with_module_context(templar)[0]



    def _get_action_handler_with_module_context(self, templar: TemplateEngine):

        

        module_collection, separator, module_name = self._task.action.rpartition(".")

        module_prefix = module_name.split('_')[0]

        if module_collection:

                                                                                              

                                                                                               

                                       

            network_action = "{0}.{1}".format(module_collection, module_prefix)

        else:

            network_action = module_prefix



        collections = self._task.collections



                                                             

        module = self._shared_loader_obj.module_loader.find_plugin_with_context(

            self._task.action, collection_list=collections

        )

        if not module.resolved or not module.action_plugin:

            module = None

        if module is not None:

            handler_name = module.action_plugin

                                                                                         

        elif self._shared_loader_obj.action_loader.has_plugin(self._task.action, collection_list=collections):

            handler_name = self._task.action

        elif module_prefix in C.NETWORK_GROUP_MODULES and self._shared_loader_obj.action_loader.has_plugin(network_action, collection_list=collections):

            handler_name = network_action

            display.vvvv("Using network group action {handler} for {action}".format(handler=handler_name,

                                                                                    action=self._task.action),

                         host=self._play_context.remote_addr)

        else:

                                                                                                                     

            handler_name = 'ansible.legacy.normal'

            collections = None                                                                                         



                                                     

        if any(((self._connection.supports_persistence and C.USE_PERSISTENT_CONNECTIONS), self._connection.force_persistence)):



                                                                                                  

            handler_class = self._shared_loader_obj.action_loader.get(handler_name, class_only=True)

            if getattr(handler_class, '_requires_connection', True):

                                                                                                 

                self._play_context.timeout = self._connection.get_option('persistent_command_timeout')

                display.vvvv('attempting to start connection', host=self._play_context.remote_addr)

                display.vvvv('using connection plugin %s' % self._connection.transport, host=self._play_context.remote_addr)



                options = self._connection.get_options()

                socket_path = start_connection(self._play_context, options, self._task._uuid)

                display.vvvv('local domain socket path is %s' % socket_path, host=self._play_context.remote_addr)

                setattr(self._connection, '_socket_path', socket_path)

            else:

                                                                                          

                self._connection = self._get_connection({}, templar, 'local')



        handler = self._shared_loader_obj.action_loader.get(

            handler_name,

            task=self._task,

            connection=self._connection,

            play_context=self._play_context,

            loader=self._loader,

            templar=Templar._from_template_engine(templar),

            shared_loader_obj=self._shared_loader_obj,

            collection_list=collections

        )



        if not handler:

            raise AnsibleError("the handler '%s' was not found" % handler_name)



        return handler, module





CLI_STUB_NAME = 'ansible_connection_cli_stub.py'





def start_connection(play_context, options, task_uuid):

    



    env = os.environ.copy()

    env.update({

                                                                               

                                                                                          

                                                                                                                 

              

        'ANSIBLE_BECOME_PLUGINS': become_loader.print_paths(),

        'ANSIBLE_CLICONF_PLUGINS': cliconf_loader.print_paths(),

        'ANSIBLE_COLLECTIONS_PATH': to_native(os.pathsep.join(AnsibleCollectionConfig.collection_paths)),

        'ANSIBLE_CONNECTION_PLUGINS': connection_loader.print_paths(),

        'ANSIBLE_HTTPAPI_PLUGINS': httpapi_loader.print_paths(),

        'ANSIBLE_NETCONF_PLUGINS': netconf_loader.print_paths(),

        'ANSIBLE_TERMINAL_PLUGINS': terminal_loader.print_paths(),

    })

    verbosity = []

    if display.verbosity:

        verbosity.append('-%s' % ('v' * display.verbosity))



    if not (cli_stub_path := C.config.get_config_value('_ANSIBLE_CONNECTION_PATH')):

        cli_stub_path = str(pathlib.Path(scripts.__file__).parent / CLI_STUB_NAME)



    p = subprocess.Popen(

        [sys.executable, cli_stub_path, *verbosity, to_text(os.getppid()), to_text(task_uuid)],

        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,

    )



    write_to_stream(p.stdin, options)

    write_to_stream(p.stdin, play_context.serialize())



    (stdout, stderr) = p.communicate()



    if p.returncode == 0:

        result = json.loads(to_text(stdout, errors='surrogate_then_replace'))

    else:

        try:

            result = json.loads(to_text(stderr, errors='surrogate_then_replace'))

        except json.decoder.JSONDecodeError:

            result = {'error': to_text(stderr, errors='surrogate_then_replace')}



    if 'messages' in result:

        for level, message in result['messages']:

            if level == 'log':

                display.display(message, log_only=True)

            elif level in ('debug', 'v', 'vv', 'vvv', 'vvvv', 'vvvvv', 'vvvvvv'):

                getattr(display, level)(message, host=play_context.remote_addr)

            else:

                if hasattr(display, level):

                    getattr(display, level)(message)

                else:

                    display.vvvv(message, host=play_context.remote_addr)



    if 'error' in result:

        if display.verbosity > 2:

            if result.get('exception'):

                msg = "The full traceback is:\n" + result['exception']

                display.display(msg, color=C.COLOR_ERROR)

        raise AnsibleError(result['error'])



    return result['socket_path']

