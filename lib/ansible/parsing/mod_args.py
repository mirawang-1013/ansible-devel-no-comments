                                                

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import ansible.constants as C

from ansible.errors import AnsibleParserError, AnsibleError, AnsibleAssertionError

from ansible.module_utils._internal._datatag import AnsibleTagHelper

from ansible.module_utils.common.sentinel import Sentinel

from ansible.module_utils.common.text.converters import to_text

from ansible.parsing.splitter import parse_kv, split_args

from ansible.parsing.vault import EncryptedString

from ansible.plugins.loader import module_loader, action_loader

from ansible._internal._templating import _jinja_bits

from ansible.utils.display import Display

from ansible.utils.fqcn import add_internal_fqcns





                                

_BUILTIN_RAW_PARAM_MODULES_SIMPLE = set([

    'include_vars',

    'include_tasks',

    'include_role',

    'import_tasks',

    'import_role',

    'add_host',

    'group_by',

    'set_fact',

    'meta',

])

FREEFORM_ACTIONS_SIMPLE = set(C.MODULE_REQUIRE_ARGS_SIMPLE)

FREEFORM_ACTIONS = frozenset(C.MODULE_REQUIRE_ARGS)

RAW_PARAM_MODULES_SIMPLE = _BUILTIN_RAW_PARAM_MODULES_SIMPLE.union(FREEFORM_ACTIONS_SIMPLE)

                                                                 

RAW_PARAM_MODULES = frozenset(add_internal_fqcns(RAW_PARAM_MODULES_SIMPLE)).union(FREEFORM_ACTIONS)

BUILTIN_TASKS = frozenset(add_internal_fqcns((

    'meta',

    'include_tasks',

    'include_role',

    'import_tasks',

    'import_role'

)))





def _get_action_context(action_or_module, collection_list):

    module_context = module_loader.find_plugin_with_context(action_or_module, collection_list=collection_list)

    if module_context and module_context.resolved and module_context.action_plugin:

        action_or_module = module_context.action_plugin



    context = action_loader.find_plugin_with_context(action_or_module, collection_list=collection_list)

    if not context or not context.resolved:

        context = module_context

    return context





class ModuleArgsParser:



    



    def __init__(self, task_ds=None, collection_list=None):

        task_ds = {} if task_ds is None else task_ds



        if not isinstance(task_ds, dict):

            raise AnsibleAssertionError("the type of 'task_ds' should be a dict, but is a %s" % type(task_ds))

        self._task_ds = task_ds

        self._collection_list = collection_list

                                                          

        from ansible.playbook.task import Task

        from ansible.playbook.handler import Handler

                                                             

        self._task_attrs = set(Task.fattributes)

        self._task_attrs.update(set(Handler.fattributes))

                                                                                              

        self._task_attrs.update(['local_action', 'static'])

        self._task_attrs = frozenset(self._task_attrs)

        self._resolved_action = None



    def _split_module_string(self, module_string: str) -> tuple[str, str]:

        



        tokens = split_args(module_string)

        if len(tokens) > 1:

            result = (tokens[0].strip(), " ".join(tokens[1:]))

        else:

            result = (tokens[0].strip(), "")



        return AnsibleTagHelper.tag_copy(module_string, result[0]), AnsibleTagHelper.tag_copy(module_string, result[1])



    def _normalize_parameters(self, thing, action=None, additional_args=None):

        



                                                                          

                                                                            

                                                        

        final_args = dict()



        if additional_args is not Sentinel:

            if isinstance(additional_args, str) and _jinja_bits.is_possibly_all_template(additional_args):

                final_args['_variable_params'] = additional_args

            elif isinstance(additional_args, dict):

                final_args.update(additional_args)

            elif additional_args is None:

                Display().deprecated(

                    msg="Ignoring empty task `args` keyword.",

                    version="2.23",

                    help_text='A mapping or template which resolves to a mapping is required.',

                    obj=self._task_ds,

                )

            else:

                raise AnsibleParserError(

                    message='The value of the task `args` keyword is invalid.',

                    help_text='A mapping or template which resolves to a mapping is required.',

                    obj=additional_args,

                )



                                                                            

                                                                                 

                             



        if action is not None:

            args = self._normalize_new_style_args(thing, action, additional_args)

        else:

            (action, args) = self._normalize_old_style_args(thing)



                                                    

            if args and 'args' in args:

                tmp_args = args.pop('args')

                if isinstance(tmp_args, str):

                    tmp_args = parse_kv(tmp_args)

                args.update(tmp_args)



                                                                  

                                                                

        if args and action not in FREEFORM_ACTIONS:

            for arg in args:

                arg = to_text(arg)

                if arg.startswith('_ansible_'):

                    err_msg = (

                        f"Invalid parameter specified beginning with keyword '_ansible_' for action '{action !s}': '{arg !s}'. "

                        "The prefix '_ansible_' is reserved for internal use only."

                    )

                    raise AnsibleError(err_msg)



                                                                      

                                     

        if args:

            final_args.update(args)



        return (action, final_args)



    def _normalize_new_style_args(self, thing, action, additional_args):

        



        if isinstance(thing, dict):

                                                   

            args = thing

        elif isinstance(thing, str):

                                              

            check_raw = action in FREEFORM_ACTIONS

            args = parse_kv(thing, check_raw=check_raw)

            args_keys = set(args) - {'_raw_params'}



            if args_keys and additional_args is not Sentinel:

                kv_args = ', '.join(repr(arg) for arg in sorted(args_keys))



                Display().deprecated(

                    msg=f"Merging legacy k=v args ({kv_args}) into task args.",

                    help_text="Include all task args in the task `args` mapping.",

                    version="2.23",

                    obj=thing,

                )

        elif isinstance(thing, EncryptedString):

                                               

            args = dict(_raw_params=thing)

        elif thing is None:

                                                                           

            args = None

        else:

            raise AnsibleParserError("unexpected parameter type in action: %s" % type(thing), obj=self._task_ds)

        return args



    def _normalize_old_style_args(self, thing):

        



        action = None

        args = None



        if isinstance(thing, dict):

                                                                            

            Display().deprecated("Using a mapping for `action` is deprecated.", version='2.23', help_text='Use a string value for `action`.', obj=thing)

            thing = thing.copy()

            if 'module' in thing:

                action, module_args = self._split_module_string(thing['module'])

                args = thing.copy()

                check_raw = action in FREEFORM_ACTIONS

                args.update(parse_kv(module_args, check_raw=check_raw))

                del args['module']



        elif isinstance(thing, str):

                                                      

            (action, args) = self._split_module_string(thing)

            check_raw = action in FREEFORM_ACTIONS

            args = parse_kv(args, check_raw=check_raw)



        else:

                                                   

            raise AnsibleParserError("unexpected parameter type in action: %s" % type(thing), obj=self._task_ds)



        return (action, args)



    def parse(self, skip_action_validation=False):

        



        action = None

        delegate_to = self._task_ds.get('delegate_to', Sentinel)

        args = dict()



                                                                          

                                                                           

                                                                          

        additional_args = self._task_ds.get('args', Sentinel)



                                                                      

                

        if 'action' in self._task_ds:

                                              

            thing = self._task_ds['action']

            action, args = self._normalize_parameters(thing, additional_args=additional_args)



                      

        if 'local_action' in self._task_ds:

                                                                    

            if action is not None:

                raise AnsibleParserError("action and local_action are mutually exclusive", obj=self._task_ds)

            thing = self._task_ds.get('local_action', '')

            delegate_to = 'localhost'

            action, args = self._normalize_parameters(thing, additional_args=additional_args)



                                                          



                                                                                                

        non_task_ds = dict((k, v) for k, v in self._task_ds.items() if (k not in self._task_attrs) and (not k.startswith('with_')))



                                                                                 

        for item, value in non_task_ds.items():

            if item in BUILTIN_TASKS:

                is_action_candidate = True

            elif skip_action_validation:

                is_action_candidate = True

            else:

                try:

                                                                                                   

                    context = _get_action_context(item, self._collection_list)

                except AnsibleError as e:

                    if e.obj is None:

                        e.obj = self._task_ds

                    raise e



                is_action_candidate = context.resolved and bool(context.redirect_list)

                if is_action_candidate:

                    self._resolved_action = context.resolved_fqcn



            if is_action_candidate:

                                                                

                if action is not None:

                    raise AnsibleParserError("conflicting action statements: %s, %s" % (action, item), obj=self._task_ds)



                action = item

                thing = value

                action, args = self._normalize_parameters(thing, action=action, additional_args=additional_args)



                                                                                

        if action is None:

            if non_task_ds:                                                          

                bad_action = list(non_task_ds.keys())[0]

                raise AnsibleParserError("couldn't resolve module/action '{0}'. This often indicates a "

                                         "misspelling, missing collection, or incorrect module path.".format(bad_action),

                                         obj=self._task_ds)

            else:

                raise AnsibleParserError("no module/action detected in task.",

                                         obj=self._task_ds)



        return action, args, delegate_to

