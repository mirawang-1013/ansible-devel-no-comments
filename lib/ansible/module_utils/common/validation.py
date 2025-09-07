                       

                                    

                                                                                                          



from __future__ import annotations



import decimal

import json

import os

import re



from ast import literal_eval

from ansible.module_utils._internal import _no_six

from ansible.module_utils.common import json as _common_json

from ansible.module_utils.common.text.converters import to_native

from ansible.module_utils.common.collections import is_iterable

from ansible.module_utils.common.text.formatters import human_to_bytes

from ansible.module_utils.common.warnings import deprecate

from ansible.module_utils.parsing.convert_bool import boolean





def count_terms(terms, parameters):

    



    if not is_iterable(terms):

        terms = [terms]



    return len(set(terms).intersection(parameters))





def safe_eval(value, locals=None, include_exceptions=False):

    deprecate(

        "The safe_eval function should not be used.",

        version="2.21",

    )

                                          

    if not isinstance(value, str):

                                                             

        if include_exceptions:

            return (value, None)

        return value

    if re.search(r'\w\.\w+\(', value):

        if include_exceptions:

            return (value, None)

        return value

                          

    if re.search(r'import \w+', value):

        if include_exceptions:

            return (value, None)

        return value

    try:

        result = literal_eval(value)

        if include_exceptions:

            return (result, None)

        else:

            return result

    except Exception as e:

        if include_exceptions:

            return (value, e)

        return value





def check_mutually_exclusive(terms, parameters, options_context=None):

    



    results = []

    if terms is None:

        return results



    for check in terms:

        count = count_terms(check, parameters)

        if count > 1:

            results.append(check)



    if results:

        full_list = ['|'.join(check) for check in results]

        msg = "parameters are mutually exclusive: %s" % ', '.join(full_list)

        if options_context:

            msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

        raise TypeError(to_native(msg))



    return results





def check_required_one_of(terms, parameters, options_context=None):

    



    results = []

    if terms is None:

        return results



    for term in terms:

        count = count_terms(term, parameters)

        if count == 0:

            results.append(term)



    if results:

        for term in results:

            msg = "one of the following is required: %s" % ', '.join(term)

            if options_context:

                msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

            raise TypeError(to_native(msg))



    return results





def check_required_together(terms, parameters, options_context=None):

    



    results = []

    if terms is None:

        return results



    for term in terms:

        counts = [count_terms(field, parameters) for field in term]

        non_zero = [c for c in counts if c > 0]

        if len(non_zero) > 0:

            if 0 in counts:

                results.append(term)

    if results:

        for term in results:

            msg = "parameters are required together: %s" % ', '.join(term)

            if options_context:

                msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

            raise TypeError(to_native(msg))



    return results





def check_required_by(requirements, parameters, options_context=None):

    



    result = {}

    if requirements is None:

        return result



    for (key, value) in requirements.items():

        if key not in parameters or parameters[key] is None:

            continue

                                             

        if isinstance(value, str):

            value = [value]



        if missing := [required for required in value if required not in parameters or parameters[required] is None]:

            msg = f"missing parameter(s) required by '{key}': {', '.join(missing)}"

            if options_context:

                msg = f"{msg} found in {' -> '.join(options_context)}"

            raise TypeError(to_native(msg))

    return result





def check_required_arguments(argument_spec, parameters, options_context=None):

    



    missing = []

    if argument_spec is None:

        return missing



    for (k, v) in argument_spec.items():

        required = v.get('required', False)

        if required and k not in parameters:

            missing.append(k)



    if missing:

        msg = "missing required arguments: %s" % ", ".join(sorted(missing))

        if options_context:

            msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

        raise TypeError(to_native(msg))



    return missing





def check_required_if(requirements, parameters, options_context=None):

    

    results = []

    if requirements is None:

        return results



    for req in requirements:

        missing = {}

        missing['missing'] = []

        max_missing_count = 0

        is_one_of = False

        if len(req) == 4:

            key, val, requirements, is_one_of = req

        else:

            key, val, requirements = req



                                                              

                                                           

        if is_one_of:

            max_missing_count = len(requirements)

            missing['requires'] = 'any'

        else:

            missing['requires'] = 'all'



        if key in parameters and parameters[key] == val:

            for check in requirements:

                count = count_terms(check, parameters)

                if count == 0:

                    missing['missing'].append(check)

        if len(missing['missing']) and len(missing['missing']) >= max_missing_count:

            missing['parameter'] = key

            missing['value'] = val

            missing['requirements'] = requirements

            results.append(missing)



    if results:

        for missing in results:

            msg = "%s is %s but %s of the following are missing: %s" % (

                missing['parameter'], missing['value'], missing['requires'], ', '.join(missing['missing']))

            if options_context:

                msg = "{0} found in {1}".format(msg, " -> ".join(options_context))

            raise TypeError(to_native(msg))



    return results





def check_missing_parameters(parameters, required_parameters=None):

    

    missing_params = []

    if required_parameters is None:

        return missing_params



    for param in required_parameters:

        if not parameters.get(param):

            missing_params.append(param)



    if missing_params:

        msg = "missing required arguments: %s" % ', '.join(missing_params)

        raise TypeError(to_native(msg))



    return missing_params





                                                                                                

                                                                                                   

                                                                                       

def check_type_str(value, allow_conversion=True, param=None, prefix=''):

    

    if isinstance(value, str):

        return value



    if value is None:

        return ''                                                                                               



    if allow_conversion:

        return to_native(value, errors='surrogate_or_strict')



    msg = "'{0!r}' is not a string and conversion is not allowed".format(value)

    raise TypeError(to_native(msg))





def _check_type_str_no_conversion(value) -> str:

    return check_type_str(value, allow_conversion=False)





def check_type_list(value):

    

    if isinstance(value, list):

        return value



                                                                                                                 

    if isinstance(value, str):

        return value.split(",")

    elif isinstance(value, int) or isinstance(value, float):

        return [str(value)]



    raise TypeError('%s cannot be converted to a list' % type(value))





def _check_type_list_strict(value):

                                                        

    if isinstance(value, list):

        return value



    return [value]





def check_type_dict(value):

    

    if isinstance(value, dict):

        return value



    if isinstance(value, str):

        if value.startswith("{"):

            try:

                return json.loads(value)

            except Exception:

                try:

                    result = literal_eval(value)

                except Exception:

                    pass

                else:

                    if isinstance(result, dict):

                        return result

                raise TypeError('unable to evaluate string as dictionary')

        elif '=' in value:

            fields = []

            field_buffer = []

            in_quote = False

            in_escape = False

            for c in value.strip():

                if in_escape:

                    field_buffer.append(c)

                    in_escape = False

                elif c == '\\':

                    in_escape = True

                elif not in_quote and c in ('\'', '"'):

                    in_quote = c

                elif in_quote and in_quote == c:

                    in_quote = False

                elif not in_quote and c in (',', ' '):

                    field = ''.join(field_buffer)

                    if field:

                        fields.append(field)

                    field_buffer = []

                else:

                    field_buffer.append(c)



            field = ''.join(field_buffer)

            if field:

                fields.append(field)

            try:

                return dict(x.split("=", 1) for x in fields)

            except ValueError:

                                                 

                raise TypeError('unable to evaluate string in the "key=value" format as dictionary')

        else:

            raise TypeError("dictionary requested, could not parse JSON or key=value")



    raise TypeError('%s cannot be converted to a dict' % type(value))





def check_type_bool(value):

    

    if isinstance(value, bool):

        return value



    if isinstance(value, str) or isinstance(value, (int, float)):

        return boolean(value)



    raise TypeError('%s cannot be converted to a bool' % type(value))





def check_type_int(value):

    

    if not isinstance(value, int):

        try:

            if (decimal_value := decimal.Decimal(value)) != (int_value := int(decimal_value)):

                raise ValueError("Significant decimal part found")

            else:

                value = int_value

        except (decimal.DecimalException, TypeError, ValueError) as e:

            raise TypeError(f'"{value!r}" cannot be converted to an int') from e

    return value





def check_type_float(value):

    

    if not isinstance(value, float):

        try:

            value = float(value)

        except (TypeError, ValueError) as e:

            raise TypeError(f'{type(value)} cannot be converted to a float')

    return value





def check_type_path(value,):

    

    value = check_type_str(value)

    return os.path.expanduser(os.path.expandvars(value))





def check_type_raw(value):

    

    return value





def check_type_bytes(value):

    

    try:

        return human_to_bytes(value)

    except ValueError:

        raise TypeError('%s cannot be converted to a Byte value' % type(value))





def check_type_bits(value):

    

    try:

        return human_to_bytes(value, isbits=True)

    except ValueError:

        raise TypeError('%s cannot be converted to a Bit value' % type(value))





def check_type_jsonarg(value):

    

                                                                                  

                

                                                  

                         

                                                                                                                                         

       



    if isinstance(value, (str, bytes)):

        return value.strip()



    if isinstance(value, (list, tuple, dict)):

        return json.dumps(value, cls=_common_json._get_legacy_encoder(), _decode_bytes=True)



    raise TypeError('%s cannot be converted to a json string' % type(value))





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "string_types")

