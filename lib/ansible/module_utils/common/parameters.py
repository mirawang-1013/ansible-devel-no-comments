                       

                                    

                                                                                                          



from __future__ import annotations



import datetime

import os

import typing as t



from collections import deque

from collections.abc import (

    KeysView,

    Set,

    Sequence,

    Mapping,

    MutableMapping,

    MutableSet,

    MutableSequence,

)

from itertools import chain                                 



from ansible.module_utils.common.collections import is_iterable

from ansible.module_utils._internal import _no_six

from ansible.module_utils._internal._datatag import AnsibleSerializable, AnsibleTagHelper

from ansible.module_utils.common.text.converters import to_bytes, to_native, to_text

from ansible.module_utils.common.warnings import warn

from ansible.module_utils.datatag import native_type_name

from ansible.module_utils.errors import (

    AliasError,

    AnsibleFallbackNotFound,

    AnsibleValidationErrorMultiple,

    ArgumentTypeError,

    ArgumentValueError,

    ElementError,

    MutuallyExclusiveError,

    NoLogError,

    RequiredByError,

    RequiredError,

    RequiredIfError,

    RequiredOneOfError,

    RequiredTogetherError,

    SubParameterTypeError,

)

from ansible.module_utils.parsing.convert_bool import BOOLEANS_FALSE, BOOLEANS_TRUE

from ansible.module_utils.common.validation import (

    check_mutually_exclusive,

    check_required_arguments,

    check_required_together,

    check_required_one_of,

    check_required_if,

    check_required_by,

    check_type_bits,

    check_type_bool,

    check_type_bytes,

    check_type_dict,

    check_type_float,

    check_type_int,

    check_type_jsonarg,

    check_type_list,

    check_type_path,

    check_type_raw,

    check_type_str,

)



                                 

NoneType = type(None)



_ADDITIONAL_CHECKS = (

    {'func': check_required_together, 'attr': 'required_together', 'err': RequiredTogetherError},

    {'func': check_required_one_of, 'attr': 'required_one_of', 'err': RequiredOneOfError},

    {'func': check_required_if, 'attr': 'required_if', 'err': RequiredIfError},

    {'func': check_required_by, 'attr': 'required_by', 'err': RequiredByError},

)



                                                    

                                                    

                                                                            

PASS_VARS: dict[str, t.Any] = {

    'check_mode': ('check_mode', False),

    'debug': ('_debug', False),

    'diff': ('_diff', False),

    'keep_remote_files': ('_keep_remote_files', False),

    'ignore_unknown_opts': ('_ignore_unknown_opts', False),

    'module_name': ('_name', None),

    'no_log': ('no_log', False),

    'remote_tmp': ('_remote_tmp', None),

    'target_log_info': ('_target_log_info', None),

    'selinux_special_fs': ('_selinux_special_fs', ['fuse', 'nfs', 'vboxsf', 'ramfs', '9p', 'vfat']),

    'shell_executable': ('_shell', '/bin/sh'),

    'socket': ('_socket_path', None),

    'syslog_facility': ('_syslog_facility', 'INFO'),

    'tmpdir': ('_tmpdir', None),

    'tracebacks_for': ('_tracebacks_for', frozenset()),

    'verbosity': ('_verbosity', 0),

    'version': ('ansible_version', '0.0'),

}



PASS_BOOLS = ('check_mode', 'debug', 'diff', 'keep_remote_files', 'ignore_unknown_opts', 'no_log')



DEFAULT_TYPE_VALIDATORS = {

    'str': check_type_str,

    'list': check_type_list,

    'dict': check_type_dict,

    'bool': check_type_bool,

    'int': check_type_int,

    'float': check_type_float,

    'path': check_type_path,

    'raw': check_type_raw,

    'jsonarg': check_type_jsonarg,

    'json': check_type_jsonarg,

    'bytes': check_type_bytes,

    'bits': check_type_bits,

}





def _get_type_validator(wanted):

    



                                        

    if not callable(wanted):

        if wanted is None:

                                         

            wanted = 'str'



        type_checker = DEFAULT_TYPE_VALIDATORS.get(wanted)



                                             

    else:

        type_checker = wanted

        wanted = getattr(wanted, '__name__', to_native(type(wanted)))



    return type_checker, wanted





def _get_legal_inputs(argument_spec, parameters, aliases=None):

    if aliases is None:

        aliases = _handle_aliases(argument_spec, parameters)



    return list(aliases.keys()) + list(argument_spec.keys())





def _get_unsupported_parameters(argument_spec, parameters, legal_inputs=None, options_context=None, store_supported=None):

    



    if legal_inputs is None:

        legal_inputs = _get_legal_inputs(argument_spec, parameters)



    unsupported_parameters = set()

    for k in parameters.keys():

        if k not in legal_inputs:

            context = k

            if options_context:

                context = tuple(options_context + [k])



            unsupported_parameters.add(context)



            if store_supported is not None:

                supported_aliases = _handle_aliases(argument_spec, parameters)

                supported_params = []

                for option in legal_inputs:

                    if option in supported_aliases:

                        continue

                    supported_params.append(option)



                store_supported.update({context: (supported_params, supported_aliases)})



    return unsupported_parameters





def _handle_aliases(argument_spec, parameters, alias_warnings=None, alias_deprecations=None):

    



    aliases_results = {}               



    for (k, v) in argument_spec.items():

        aliases = v.get('aliases', None)

        default = v.get('default', None)

        required = v.get('required', False)



        if alias_deprecations is not None:

            for alias in argument_spec[k].get('deprecated_aliases', []):

                if alias.get('name') in parameters:

                    alias_deprecations.append(alias)



        if default is not None and required:

                                                                       

            raise ValueError("internal error: required and default are mutually exclusive for %s" % k)



        if aliases is None:

            continue



        if not is_iterable(aliases) or isinstance(aliases, (bytes, str)):

            raise TypeError('internal error: aliases must be a list or tuple')



        for alias in aliases:

            aliases_results[alias] = k

            if alias in parameters:

                if k in parameters and alias_warnings is not None:

                    alias_warnings.append((k, alias))

                parameters[k] = parameters[alias]



    return aliases_results





def _list_deprecations(argument_spec, parameters, prefix=''):

    



    deprecations = []

    for arg_name, arg_opts in argument_spec.items():

        if arg_name in parameters:

            if prefix:

                sub_prefix = '%s["%s"]' % (prefix, arg_name)

            else:

                sub_prefix = arg_name

            if arg_opts.get('removed_at_date') is not None:

                deprecations.append({

                    'msg': "Param '%s' is deprecated. See the module docs for more information" % sub_prefix,

                    'date': arg_opts.get('removed_at_date'),

                    'collection_name': arg_opts.get('removed_from_collection'),

                })

            elif arg_opts.get('removed_in_version') is not None:

                deprecations.append({

                    'msg': "Param '%s' is deprecated. See the module docs for more information" % sub_prefix,

                    'version': arg_opts.get('removed_in_version'),

                    'collection_name': arg_opts.get('removed_from_collection'),

                })

                                     

            sub_argument_spec = arg_opts.get('options')

            if sub_argument_spec is not None:

                sub_arguments = parameters[arg_name]

                if isinstance(sub_arguments, Mapping):

                    sub_arguments = [sub_arguments]

                if isinstance(sub_arguments, list):

                    for sub_params in sub_arguments:

                        if isinstance(sub_params, Mapping):

                            deprecations.extend(_list_deprecations(sub_argument_spec, sub_params, prefix=sub_prefix))



    return deprecations





def _list_no_log_values(argument_spec, params):

    



    no_log_values = set()

    for arg_name, arg_opts in argument_spec.items():

        if arg_opts.get('no_log', False):

                                                   

            no_log_object = params.get(arg_name, None)



            if no_log_object:

                try:

                    no_log_values.update(_return_datastructure_name(no_log_object))

                except TypeError as e:

                    raise TypeError('Failed to convert "%s": %s' % (arg_name, to_native(e)))



                                           

        sub_argument_spec = arg_opts.get('options')

        if sub_argument_spec is not None:

            wanted_type = arg_opts.get('type')

            sub_parameters = params.get(arg_name)



            if sub_parameters is not None:

                if wanted_type == 'dict' or (wanted_type == 'list' and arg_opts.get('elements', '') == 'dict'):

                                                                                                         

                    if not isinstance(sub_parameters, list):

                        sub_parameters = [sub_parameters]



                    for sub_param in sub_parameters:

                                                                              



                        if isinstance(sub_param, str):

                            sub_param = check_type_dict(sub_param)



                        if not isinstance(sub_param, Mapping):

                            raise TypeError("Value '{1}' in the sub parameter field '{0}' must be a {2}, "

                                            "not '{1.__class__.__name__}'".format(arg_name, sub_param, wanted_type))



                        no_log_values.update(_list_no_log_values(sub_argument_spec, sub_param))



    return no_log_values





def _return_datastructure_name(obj):

    

    if isinstance(obj, (str, bytes)):

        if obj:

            yield to_native(obj, errors='surrogate_or_strict')

        return

    elif isinstance(obj, Mapping):

        for element in obj.items():

            yield from _return_datastructure_name(element[1])

    elif is_iterable(obj):

        for element in obj:

            yield from _return_datastructure_name(element)

    elif obj is None or isinstance(obj, bool):

                                                               

        return

    elif isinstance(obj, (int, float)):

        yield to_native(obj, nonstring='simplerepr')

    else:

        raise TypeError('Unknown parameter type: %s' % (type(obj)))





def _remove_values_conditions(value, no_log_strings, deferred_removals):

    

    original_value = value



    if isinstance(value, (str, bytes)):

                              

        native_str_value = value

        if isinstance(value, str):

            value_is_text = True

        elif isinstance(value, bytes):

            value_is_text = False

            native_str_value = to_text(value, errors='surrogate_or_strict')



        if native_str_value in no_log_strings:

            return 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER'

        for omit_me in no_log_strings:

            native_str_value = native_str_value.replace(omit_me, '*' * 8)



        if value_is_text and isinstance(native_str_value, bytes):

            value = to_text(native_str_value, encoding='utf-8', errors='surrogate_then_replace')

        elif not value_is_text and isinstance(native_str_value, str):

            value = to_bytes(native_str_value, encoding='utf-8', errors='surrogate_then_replace')

        else:

            value = native_str_value



    elif value is True or value is False or value is None:

        return value



    elif isinstance(value, Sequence):

        new_value = AnsibleTagHelper.tag_copy(original_value, [])

        deferred_removals.append((value, new_value))

        return new_value



    elif isinstance(value, Set):

        new_value = AnsibleTagHelper.tag_copy(original_value, set())

        deferred_removals.append((value, new_value))

        return new_value



    elif isinstance(value, Mapping):

        new_value = AnsibleTagHelper.tag_copy(original_value, {})

        deferred_removals.append((value, new_value))

        return new_value



    elif isinstance(value, (int, float)):

        stringy_value = to_native(value, encoding='utf-8', errors='surrogate_or_strict')

        if stringy_value in no_log_strings:

            return 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER'

        for omit_me in no_log_strings:

            if omit_me in stringy_value:

                return 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER'



    elif isinstance(value, (datetime.datetime, datetime.date, datetime.time)):

        return value

    elif isinstance(value, AnsibleSerializable):

        return value

    else:

        raise TypeError('Value of unknown type: %s, %s' % (type(value), value))



    value = AnsibleTagHelper.tag_copy(original_value, value)



    return value





def _set_defaults(argument_spec, parameters, set_default=True):

    



    no_log_values = set()

    for param, value in argument_spec.items():



                                                                                       

                                                                            

        default = value.get('default', None)



                                                                          

                                                                         

        if param not in parameters and (default is not None or set_default):

                                                                       

            if value.get('no_log', False) and default:

                no_log_values.add(default)



            parameters[param] = default



    return no_log_values





def _sanitize_keys_conditions(value, no_log_strings, ignore_keys, deferred_removals):

    

    if isinstance(value, (str, bytes)):

        return value



    if isinstance(value, Sequence):

        if isinstance(value, MutableSequence):

            new_value = type(value)()

        else:

            new_value = []                        

        deferred_removals.append((value, new_value))

        return new_value



    if isinstance(value, Set):

        if isinstance(value, MutableSet):

            new_value = type(value)()

        else:

            new_value = set()                        

        deferred_removals.append((value, new_value))

        return new_value



    if isinstance(value, Mapping):

        if isinstance(value, MutableMapping):

            new_value = type(value)()

        else:

            new_value = {}                        

        deferred_removals.append((value, new_value))

        return new_value



    if isinstance(value, (int, float, bool, NoneType)):

        return value



    if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):

        return value



    raise TypeError('Value of unknown type: %s, %s' % (type(value), value))





def _validate_elements(wanted_type, parameter, values, options_context=None, errors=None):



    if errors is None:

        errors = AnsibleValidationErrorMultiple()



    type_checker, wanted_element_type = _get_type_validator(wanted_type)

    validated_parameters = []

                                                                                                       

                                                                            

    kwargs = {}

    if wanted_element_type == 'str' and isinstance(wanted_type, str):

        if isinstance(parameter, str):

            kwargs['param'] = parameter

        elif isinstance(parameter, dict):

            kwargs['param'] = list(parameter.keys())[0]



    for value in values:

        try:

            validated_parameters.append(type_checker(value, **kwargs))

        except (TypeError, ValueError) as e:

            msg = "Elements value for option '%s'" % parameter

            if options_context:

                msg += " found in '%s'" % " -> ".join(options_context)

            msg += " is of type %s and we were unable to convert to %s: %s" % (native_type_name(value), wanted_element_type, to_native(e))

            errors.append(ElementError(msg))

    return validated_parameters





def _validate_argument_types(argument_spec, parameters, prefix='', options_context=None, errors=None):

    



    if errors is None:

        errors = AnsibleValidationErrorMultiple()



    for param, spec in argument_spec.items():

        if param not in parameters:

            continue



        value = parameters[param]

        if value is None and not spec.get('required') and spec.get('default') is None:

            continue



        wanted_type = spec.get('type')

        type_checker, wanted_name = _get_type_validator(wanted_type)

                                                                                                           

                                                                                

        kwargs = {}

        if wanted_name == 'str' and isinstance(wanted_type, str):

            kwargs['param'] = list(parameters.keys())[0]



                                                                       

            if prefix:

                kwargs['prefix'] = prefix



        try:

            parameters[param] = type_checker(value, **kwargs)

            elements_wanted_type = spec.get('elements', None)

            if elements_wanted_type:

                elements = parameters[param]

                if not isinstance(parameters[param], list) or not isinstance(elements, list):

                    msg = "Invalid type %s for option '%s'" % (wanted_name, elements)

                    if options_context:

                        msg += " found in '%s'." % " -> ".join(options_context)

                    msg += ", elements value check is supported only with 'list' type"

                    errors.append(ArgumentTypeError(msg))

                parameters[param] = _validate_elements(elements_wanted_type, param, elements, options_context, errors)



        except (TypeError, ValueError) as e:

            msg = "argument '%s' is of type %s" % (param, native_type_name(value))

            if options_context:

                msg += " found in '%s'." % " -> ".join(options_context)

            msg += " and we were unable to convert to %s: %s" % (wanted_name, to_native(e))

            errors.append(ArgumentTypeError(msg))





def _validate_argument_values(argument_spec, parameters, options_context=None, errors=None):

    



    if errors is None:

        errors = AnsibleValidationErrorMultiple()



    for param, spec in argument_spec.items():

        choices = spec.get('choices')

        if choices is None:

            continue



        if isinstance(choices, (frozenset, KeysView, Sequence)) and not isinstance(choices, (bytes, str)):

            if param in parameters:

                                                                       

                if isinstance(parameters[param], list):

                    diff_list = [item for item in parameters[param] if item not in choices]

                    if diff_list:

                        choices_str = ", ".join([to_native(c) for c in choices])

                        diff_str = ", ".join([to_native(c) for c in diff_list])

                        msg = "value of %s must be one or more of: %s. Got no match for: %s" % (param, choices_str, diff_str)

                        if options_context:

                            msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

                        errors.append(ArgumentValueError(msg))

                elif parameters[param] not in choices:

                                                                                                                           

                                                                                           

                    if parameters[param] == 'False':

                        overlap = BOOLEANS_FALSE.intersection(choices)

                        if len(overlap) == 1:

                                                

                            (parameters[param],) = overlap



                    if parameters[param] == 'True':

                        overlap = BOOLEANS_TRUE.intersection(choices)

                        if len(overlap) == 1:

                            (parameters[param],) = overlap



                    if parameters[param] not in choices:

                        choices_str = ", ".join([to_native(c) for c in choices])

                        msg = "value of %s must be one of: %s, got: %s" % (param, choices_str, parameters[param])

                        if options_context:

                            msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

                        errors.append(ArgumentValueError(msg))

        else:

            msg = "internal error: choices for argument %s are not iterable: %s" % (param, choices)

            if options_context:

                msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

            errors.append(ArgumentTypeError(msg))





def _validate_sub_spec(

    argument_spec,

    parameters,

    prefix="",

    options_context=None,

    errors=None,

    no_log_values=None,

    unsupported_parameters=None,

    supported_parameters=None,

    alias_deprecations=None,

):

    



    if options_context is None:

        options_context = []



    if errors is None:

        errors = AnsibleValidationErrorMultiple()



    if no_log_values is None:

        no_log_values = set()



    if unsupported_parameters is None:

        unsupported_parameters = set()

    if supported_parameters is None:

        supported_parameters = dict()



    for param, value in argument_spec.items():

        wanted = value.get('type')

        if wanted == 'dict' or (wanted == 'list' and value.get('elements', '') == 'dict'):

            sub_spec = value.get('options')

            if value.get('apply_defaults', False):

                if sub_spec is not None:

                    if parameters.get(param) is None:

                        parameters[param] = {}

                else:

                    continue

            elif sub_spec is None or param not in parameters or parameters[param] is None:

                continue



                                                        

            options_context.append(param)



                                                        

            if not isinstance(parameters[param], Sequence) or isinstance(parameters[param], str):

                elements = [parameters[param]]

            else:

                elements = parameters[param]



            for idx, sub_parameters in enumerate(elements):

                no_log_values.update(set_fallbacks(sub_spec, sub_parameters))



                if not isinstance(sub_parameters, dict):

                    errors.append(SubParameterTypeError("value of '%s' must be of type dict or list of dicts" % param))

                    continue



                                                 

                new_prefix = prefix + param

                if wanted == 'list':

                    new_prefix += '[%d]' % idx

                new_prefix += '.'



                alias_warnings = []

                alias_deprecations_sub = []

                try:

                    options_aliases = _handle_aliases(sub_spec, sub_parameters, alias_warnings, alias_deprecations_sub)

                except (TypeError, ValueError) as e:

                    options_aliases = {}

                    errors.append(AliasError(to_native(e)))



                for option, alias in alias_warnings:

                    warn('Both option %s%s and its alias %s%s are set.' % (new_prefix, option, new_prefix, alias))



                if alias_deprecations is not None:

                    for deprecation in alias_deprecations_sub:

                        alias_deprecations.append({

                            'name': '%s%s' % (new_prefix, deprecation['name']),

                            'version': deprecation.get('version'),

                            'date': deprecation.get('date'),

                            'collection_name': deprecation.get('collection_name'),

                        })



                try:

                    no_log_values.update(_list_no_log_values(sub_spec, sub_parameters))

                except TypeError as te:

                    errors.append(NoLogError(to_native(te)))



                legal_inputs = _get_legal_inputs(sub_spec, sub_parameters, options_aliases)

                unsupported_parameters.update(

                    _get_unsupported_parameters(

                        sub_spec,

                        sub_parameters,

                        legal_inputs,

                        options_context,

                        store_supported=supported_parameters,

                    )

                )



                try:

                    check_mutually_exclusive(value.get('mutually_exclusive'), sub_parameters, options_context)

                except TypeError as e:

                    errors.append(MutuallyExclusiveError(to_native(e)))



                no_log_values.update(_set_defaults(sub_spec, sub_parameters, False))



                try:

                    check_required_arguments(sub_spec, sub_parameters, options_context)

                except TypeError as e:

                    errors.append(RequiredError(to_native(e)))



                _validate_argument_types(sub_spec, sub_parameters, new_prefix, options_context, errors=errors)

                _validate_argument_values(sub_spec, sub_parameters, options_context, errors=errors)



                for check in _ADDITIONAL_CHECKS:

                    try:

                        check['func'](value.get(check['attr']), sub_parameters, options_context)

                    except TypeError as e:

                        errors.append(check['err'](to_native(e)))



                no_log_values.update(_set_defaults(sub_spec, sub_parameters))



                                     

                _validate_sub_spec(

                    sub_spec, sub_parameters, new_prefix, options_context, errors, no_log_values,

                    unsupported_parameters, supported_parameters, alias_deprecations)



            options_context.pop()





def env_fallback(*args, **kwargs):

    



    for arg in args:

        if arg in os.environ:

            return os.environ[arg]

    raise AnsibleFallbackNotFound





def set_fallbacks(argument_spec, parameters):

    no_log_values = set()

    for param, value in argument_spec.items():

        fallback = value.get('fallback', (None,))

        fallback_strategy = fallback[0]

        fallback_args = []

        fallback_kwargs = {}

        if param not in parameters and fallback_strategy is not None:

            for item in fallback[1:]:

                if isinstance(item, dict):

                    fallback_kwargs = item

                else:

                    fallback_args = item

            try:

                fallback_value = fallback_strategy(*fallback_args, **fallback_kwargs)

            except AnsibleFallbackNotFound:

                continue

            else:

                if value.get('no_log', False) and fallback_value:

                    no_log_values.add(fallback_value)

                parameters[param] = fallback_value



    return no_log_values





def sanitize_keys(obj, no_log_strings, ignore_keys=frozenset()):

    



    deferred_removals = deque()



    no_log_strings = [to_native(s, errors='surrogate_or_strict') for s in no_log_strings]

    new_value = _sanitize_keys_conditions(obj, no_log_strings, ignore_keys, deferred_removals)



    while deferred_removals:

        old_data, new_data = deferred_removals.popleft()



        if isinstance(new_data, Mapping):

            for old_key, old_elem in old_data.items():

                if old_key in ignore_keys or old_key.startswith('_ansible'):

                    new_data[old_key] = _sanitize_keys_conditions(old_elem, no_log_strings, ignore_keys, deferred_removals)

                else:

                                                                                       

                                                                                 

                    new_key = _remove_values_conditions(old_key, no_log_strings, None)

                    new_data[new_key] = _sanitize_keys_conditions(old_elem, no_log_strings, ignore_keys, deferred_removals)

        else:

            for elem in old_data:

                new_elem = _sanitize_keys_conditions(elem, no_log_strings, ignore_keys, deferred_removals)

                if isinstance(new_data, MutableSequence):

                    new_data.append(new_elem)

                elif isinstance(new_data, MutableSet):

                    new_data.add(new_elem)

                else:

                    raise TypeError('Unknown container type encountered when removing private values from keys')



    return new_value





def remove_values(value, no_log_strings):

    



    deferred_removals = deque()



    no_log_strings = [to_native(s, errors='surrogate_or_strict') for s in no_log_strings]

    new_value = _remove_values_conditions(value, no_log_strings, deferred_removals)



    while deferred_removals:

        old_data, new_data = deferred_removals.popleft()

        if isinstance(new_data, Mapping):

            for old_key, old_elem in old_data.items():

                new_elem = _remove_values_conditions(old_elem, no_log_strings, deferred_removals)

                new_data[old_key] = new_elem

        else:

            for elem in old_data:

                new_elem = _remove_values_conditions(elem, no_log_strings, deferred_removals)

                if isinstance(new_data, MutableSequence):

                    new_data.append(new_elem)

                elif isinstance(new_data, MutableSet):

                    new_data.add(new_elem)

                else:

                    raise TypeError('Unknown container type encountered when removing private values from output')



    return new_value





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "binary_type", "text_type", "integer_types", "string_types", "PY2", "PY3")

