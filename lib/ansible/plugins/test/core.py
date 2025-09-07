                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import functools

import re

import operator as py_operator



from collections.abc import MutableMapping, MutableSequence



from jinja2.tests import test_defined, test_undefined



from ansible.module_utils.compat.version import LooseVersion, StrictVersion



from ansible import errors

from ansible.module_utils.common.text.converters import to_native, to_text, to_bytes

from ansible._internal._templating._jinja_common import Marker, UndefinedMarker

from ansible.module_utils.parsing.convert_bool import boolean

from ansible.template import accept_args_markers

from ansible.parsing.vault import is_encrypted_file, VaultHelper, VaultLib

from ansible.utils.display import Display

from ansible.utils.version import SemanticVersion



try:

    from packaging.version import Version as PEP440Version

    HAS_PACKAGING = True

except ImportError:

    HAS_PACKAGING = False



display = Display()





def timedout(result):

    

    if not isinstance(result, MutableMapping):

        raise errors.AnsibleFilterError("The 'timedout' test expects a dictionary")



    return bool(result.get('timedout') and bool(result['timedout'].get('period')))





def failed(result):

    

    if not isinstance(result, MutableMapping):

        raise errors.AnsibleFilterError("The 'failed' test expects a dictionary")



    return bool(result.get('failed'))





def success(result):

    

    return not bool(failed(result))





def unreachable(result):

    

    if not isinstance(result, MutableMapping):

        raise errors.AnsibleFilterError("The 'unreachable' test expects a dictionary")



    return bool(result.get('unreachable'))





def reachable(result):

    

    return bool(not unreachable(result))





def changed(result):

    

    if not isinstance(result, MutableMapping):

        raise errors.AnsibleFilterError("The 'changed' test expects a dictionary")



    if 'changed' not in result:

        changed = False

        if (

            'results' in result and                                        

            isinstance(result['results'], MutableSequence) and

            isinstance(result['results'][0], MutableMapping)

        ):

            for res in result['results']:

                if res.get('changed'):

                    changed = True

                    break

    else:

        changed = result.get('changed')



    return bool(changed)





def skipped(result):

    

    if not isinstance(result, MutableMapping):

        raise errors.AnsibleFilterError("The 'skipped' test expects a dictionary")



    return bool(result.get('skipped'))





def started(result):

    

    if not isinstance(result, MutableMapping):

        raise errors.AnsibleFilterError("The 'started' test expects a dictionary")



    if 'started' in result:

                                        

        return bool(result.get('started'))

    else:

                                                                  

        display.warning("The 'started' test expects an async task, but a non-async task was tested")

        return True





def finished(result):

    

    if not isinstance(result, MutableMapping):

        raise errors.AnsibleFilterError("The 'finished' test expects a dictionary")



    if 'finished' in result:

                                        

        return bool(result.get('finished'))

    else:

                                                                   

        display.warning("The 'finished' test expects an async task, but a non-async task was tested")

        return True





def regex(value='', pattern='', ignorecase=False, multiline=False, match_type='search'):

    

    valid_match_types = ('search', 'match', 'fullmatch')

    if match_type not in valid_match_types:

        raise errors.AnsibleTemplatePluginError(f"Invalid match_type specified. Expected one of: {', '.join(valid_match_types)}.", obj=match_type)

    value = to_text(value, errors='surrogate_or_strict')

    flags = 0

    if ignorecase:

        flags |= re.I

    if multiline:

        flags |= re.M

    _re = re.compile(pattern, flags=flags)

    return bool(getattr(_re, match_type)(value))





@accept_args_markers

def vault_encrypted(value: object) -> bool:

    

    if ciphertext := VaultHelper.get_ciphertext(value, with_tags=False):

        return VaultLib.is_encrypted(ciphertext)



    if isinstance(value, Marker):

        value.trip()



    return False





def vaulted_file(value):

    

    try:

        with open(to_bytes(value), 'rb') as f:

            return is_encrypted_file(f)

    except OSError as ex:

        raise errors.AnsibleFilterError(f"Cannot test if the file {value!r} is a vault.") from ex





def match(value, pattern='', ignorecase=False, multiline=False):

    

    return regex(value, pattern, ignorecase, multiline, 'match')





def search(value, pattern='', ignorecase=False, multiline=False):

    

    return regex(value, pattern, ignorecase, multiline, 'search')





def version_compare(value, version, operator='eq', strict=None, version_type=None):

    

    op_map = {

        '==': 'eq', '=': 'eq', 'eq': 'eq',

        '<': 'lt', 'lt': 'lt',

        '<=': 'le', 'le': 'le',

        '>': 'gt', 'gt': 'gt',

        '>=': 'ge', 'ge': 'ge',

        '!=': 'ne', '<>': 'ne', 'ne': 'ne'

    }



    type_map = {

        'loose': LooseVersion,

        'strict': StrictVersion,

        'semver': SemanticVersion,

        'semantic': SemanticVersion,

        'pep440': PEP440Version,

    }



    if strict is not None and version_type is not None:

        raise errors.AnsibleFilterError("Cannot specify both 'strict' and 'version_type'")



    if not value:

        raise errors.AnsibleFilterError("Input version value cannot be empty")



    if not version:

        raise errors.AnsibleFilterError("Version parameter to compare against cannot be empty")



    if version_type == 'pep440' and not HAS_PACKAGING:

        raise errors.AnsibleFilterError("The pep440 version_type requires the Python 'packaging' library")



    Version = LooseVersion

    if strict:

        Version = StrictVersion

    elif version_type:

        try:

            Version = type_map[version_type]

        except KeyError:

            raise errors.AnsibleFilterError(

                "Invalid version type (%s). Must be one of %s" % (version_type, ', '.join(map(repr, type_map)))

            )



    if operator in op_map:

        operator = op_map[operator]

    else:

        raise errors.AnsibleFilterError(

            'Invalid operator type (%s). Must be one of %s' % (operator, ', '.join(map(repr, op_map)))

        )



    try:

        method = getattr(py_operator, operator)

        return method(Version(to_text(value)), Version(to_text(version)))

    except Exception as e:

        raise errors.AnsibleFilterError('Version comparison failed: %s' % to_native(e))





def truthy(value, convert_bool=False):

    

    if convert_bool:

        try:

            value = boolean(value)

        except TypeError:

            pass



    return bool(value)





def falsy(value, convert_bool=False):

    

    return not truthy(value, convert_bool=convert_bool)





@accept_args_markers

@functools.wraps(test_defined)

def wrapped_test_defined(value: object) -> Marker | bool:

    

    if isinstance(value, Marker) and not isinstance(value, UndefinedMarker):

        return value



    return test_defined(value)





@accept_args_markers

@functools.wraps(test_undefined)

def wrapped_test_undefined(value: object) -> Marker | bool:

    

    if isinstance(value, Marker) and not isinstance(value, UndefinedMarker):

        return value



    return test_undefined(value)





class TestModule(object):

    



    def tests(self):

        return {

                             

            'failed': failed,

            'failure': failed,

            'succeeded': success,

            'success': success,

            'successful': success,

            'reachable': reachable,

            'unreachable': unreachable,

            'timedout': timedout,



                             

            'changed': changed,

            'change': changed,



                          

            'skipped': skipped,

            'skip': skipped,



                           

            'finished': finished,

            'started': started,



                   

            'match': match,

            'search': search,

            'regex': regex,



                                

            'version_compare': version_compare,

            'version': version_compare,



                   

            'any': any,

            'all': all,



                        

            'truthy': truthy,

            'falsy': falsy,



                   

            'vault_encrypted': vault_encrypted,

            'vaulted_file': vaulted_file,



                                                         

            'defined': wrapped_test_defined,

            'undefined': wrapped_test_undefined,

        }

