                       

                                    

                                                  

                                                                                                          



from __future__ import annotations



import codecs

import json



from ansible.module_utils._internal import _no_six





try:

    codecs.lookup_error('surrogateescape')

    HAS_SURROGATEESCAPE = True

except LookupError:

    HAS_SURROGATEESCAPE = False





_COMPOSED_ERROR_HANDLERS = frozenset((None, 'surrogate_or_replace',

                                      'surrogate_or_strict',

                                      'surrogate_then_replace'))





def to_bytes(obj, encoding='utf-8', errors=None, nonstring='simplerepr'):

    

    if isinstance(obj, bytes):

        return obj



                               

                                                          

    original_errors = errors

    if errors in _COMPOSED_ERROR_HANDLERS:

        if HAS_SURROGATEESCAPE:

            errors = 'surrogateescape'

        elif errors == 'surrogate_or_strict':

            errors = 'strict'

        else:

            errors = 'replace'



    if isinstance(obj, str):

        try:

                                                

            return obj.encode(encoding, errors)

        except UnicodeEncodeError:

            if original_errors in (None, 'surrogate_then_replace'):

                                                                                        

                                                                      



                                

                return_string = obj.encode('utf-8', 'surrogateescape')

                return_string = return_string.decode('utf-8', 'replace')

                return return_string.encode(encoding, 'replace')

            raise



                                                                              

                                                    

    if nonstring == 'simplerepr':

        try:

            value = str(obj)

        except UnicodeError:

            try:

                value = repr(obj)

            except UnicodeError:

                           

                return to_bytes('')

    elif nonstring == 'passthru':

        return obj

    elif nonstring == 'empty':

                                    

        return to_bytes('')

    elif nonstring == 'strict':

        raise TypeError('obj must be a string type')

    else:

        raise TypeError('Invalid value %s for to_bytes\' nonstring parameter' % nonstring)



    return to_bytes(value, encoding, errors)





def to_text(obj, encoding='utf-8', errors=None, nonstring='simplerepr'):

    

    if isinstance(obj, str):

        return obj



    if errors in _COMPOSED_ERROR_HANDLERS:

        if HAS_SURROGATEESCAPE:

            errors = 'surrogateescape'

        elif errors == 'surrogate_or_strict':

            errors = 'strict'

        else:

            errors = 'replace'



    if isinstance(obj, bytes):

                                                                         

                                                                            

                    

        return obj.decode(encoding, errors)



                                                                             

                                                    

    if nonstring == 'simplerepr':

        try:

            value = str(obj)

        except UnicodeError:

            try:

                value = repr(obj)

            except UnicodeError:

                           

                return u''

    elif nonstring == 'passthru':

        return obj

    elif nonstring == 'empty':

        return u''

    elif nonstring == 'strict':

        raise TypeError('obj must be a string type')

    else:

        raise TypeError('Invalid value %s for to_text\'s nonstring parameter' % nonstring)



    return to_text(value, encoding, errors)





to_native = to_text





def jsonify(data, **kwargs):

    from ansible.module_utils.common import json as _common_json

                                                                



                                                                       

                

                                                      

                         

                                                                 

       



    return json.dumps(data, cls=_common_json._get_legacy_encoder(), _decode_bytes=True, **kwargs)





def container_to_bytes(d, encoding='utf-8', errors='surrogate_or_strict'):

    

                             



    if isinstance(d, str):

        return to_bytes(d, encoding=encoding, errors=errors)

    elif isinstance(d, dict):

        return dict(container_to_bytes(o, encoding, errors) for o in d.items())

    elif isinstance(d, list):

        return [container_to_bytes(o, encoding, errors) for o in d]

    elif isinstance(d, tuple):

        return tuple(container_to_bytes(o, encoding, errors) for o in d)

    else:

        return d





def container_to_text(d, encoding='utf-8', errors='surrogate_or_strict'):

    

                             



    if isinstance(d, bytes):

                                

        return to_text(d, encoding=encoding, errors=errors)

    elif isinstance(d, dict):

        return dict(container_to_text(o, encoding, errors) for o in d.items())

    elif isinstance(d, list):

        return [container_to_text(o, encoding, errors) for o in d]

    elif isinstance(d, tuple):

        return tuple(container_to_text(o, encoding, errors) for o in d)

    else:

        return d





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "binary_type", "text_type", "iteritems")

