                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import keyword

import secrets

import uuid

import typing as t



from collections.abc import MutableMapping, MutableSequence

from json import dumps



from ansible import constants as C

from ansible import context

from ansible._internal import _json

from ansible._internal._templating import _jinja_bits

from ansible.errors import AnsibleError, AnsibleOptionsError

from ansible.module_utils.datatag import native_type_name

from ansible.module_utils.common.text.converters import to_native, to_text

from ansible.parsing.splitter import parse_kv

from ansible.parsing.dataloader import DataLoader



_MAXSIZE = 2 ** 32

cur_id = 0

node_mac = ("%012x" % uuid.getnode())[:12]

random_int = ("%08x" % secrets.randbelow(_MAXSIZE))[:8]





def get_unique_id():

    global cur_id

    cur_id += 1

    return "-".join([

        node_mac[0:8],

        node_mac[8:12],

        random_int[0:4],

        random_int[4:8],

        ("%012x" % cur_id)[:12],

    ])





def _validate_mutable_mappings(a, b):

    



                                                                          

                                             



    if not (isinstance(a, MutableMapping) and isinstance(b, MutableMapping)):

        myvars = []

        for x in [a, b]:

            try:

                myvars.append(dumps(x))

            except Exception:

                myvars.append(to_native(x))

        raise AnsibleError("failed to combine variables, expected dicts but got a '{0}' and a '{1}': \n{2}\n{3}".format(

            a.__class__.__name__, b.__class__.__name__, myvars[0], myvars[1])

        )





def combine_vars(a, b, merge=None):

    



    if merge or merge is None and C.DEFAULT_HASH_BEHAVIOUR == "merge":

        return merge_hash(a, b)



                                 

    _validate_mutable_mappings(a, b)

    result = a | b

    return result





def merge_hash(x, y, recursive=True, list_merge='replace'):

    

    if list_merge not in ('replace', 'keep', 'append', 'prepend', 'append_rp', 'prepend_rp'):

        raise AnsibleError("merge_hash: 'list_merge' argument can only be equal to 'replace', 'keep', 'append', 'prepend', 'append_rp' or 'prepend_rp'")



                            

    _validate_mutable_mappings(x, y)



                                                               

                                                             

                          

    if x == {} or x == y:

        return y.copy()

    if y == {}:

        return x



                                                             

                                                          

    x = x.copy()



                                                     

                                                             

                          

    if not recursive and list_merge == 'replace':

        x.update(y)

        return x



                                                            

                                

                                                            

                                                                       

                            

                                                     

    for key, y_value in y.items():

                             

                                                       

        if key not in x:

            x[key] = y_value

            continue

                                               



        x_value = x[key]



                                                       

                                                                     

                                               

                                              

        if isinstance(x_value, MutableMapping) and isinstance(y_value, MutableMapping):

            if recursive:

                x[key] = merge_hash(x_value, y_value, recursive, list_merge)

            else:

                x[key] = y_value

            continue



                                                       

                                                             

                                              

        if isinstance(x_value, MutableSequence) and isinstance(y_value, MutableSequence):

            if list_merge == 'replace':

                                                                      

                x[key] = y_value

            elif list_merge == 'append':

                x[key] = x_value + y_value

            elif list_merge == 'prepend':

                x[key] = y_value + x_value

            elif list_merge == 'append_rp':

                                                                                    

                                                                      

                                                                                               

                                                                                        

                                                 

                x[key] = [z for z in x_value if z not in y_value] + y_value

            elif list_merge == 'prepend_rp':

                                                                      

                x[key] = y_value + [z for z in x_value if z not in y_value]

                         

                                                              

                                                

            continue



                                                     

        x[key] = y_value



    return x





def load_extra_vars(loader: DataLoader) -> dict[str, t.Any]:



    if not getattr(load_extra_vars, 'extra_vars', None):

        extra_vars: dict[str, t.Any] = {}

        for extra_vars_opt in context.CLIARGS.get('extra_vars', tuple()):

            extra_vars_opt = to_text(extra_vars_opt, errors='surrogate_or_strict')

            if extra_vars_opt is None or not extra_vars_opt:

                continue



            if extra_vars_opt.startswith(u"@"):

                                                                    

                data = loader.load_from_file(extra_vars_opt[1:], trusted_as_template=True)

            elif extra_vars_opt[0] in [u'/', u'.']:

                raise AnsibleOptionsError("Please prepend extra_vars filename '%s' with '@'" % extra_vars_opt)

            elif extra_vars_opt[0] in [u'[', u'{']:

                                   

                data = loader.load(extra_vars_opt)

            else:

                                        

                data = parse_kv(extra_vars_opt)



            if isinstance(data, MutableMapping):

                extra_vars = combine_vars(extra_vars, data)

            else:

                raise AnsibleOptionsError("Invalid extra vars data supplied. '%s' could not be made into a dictionary" % extra_vars_opt)



        load_extra_vars.extra_vars = extra_vars



    return load_extra_vars.extra_vars





def load_options_vars(version):



    if not getattr(load_options_vars, 'options_vars', None):

        if version is None:

            version = 'Unknown'

        options_vars = {'ansible_version': version}

        attrs = {'check': 'check_mode',

                 'diff': 'diff_mode',

                 'forks': 'forks',

                 'inventory': 'inventory_sources',

                 'skip_tags': 'skip_tags',

                 'subset': 'limit',

                 'tags': 'run_tags',

                 'verbosity': 'verbosity'}



        for attr, alias in attrs.items():

            opt = context.CLIARGS.get(attr)

            if opt is not None:

                options_vars['ansible_%s' % alias] = opt



        setattr(load_options_vars, 'options_vars', options_vars)



    return load_options_vars.options_vars





def isidentifier(ident):

    

                                                                                       



    if not isinstance(ident, str):

        return False



    if not ident.isascii():

        return False



    if not ident.isidentifier():

        return False



    if keyword.iskeyword(ident):

        return False



    return True





def validate_variable_name(name: object) -> None:

    

    if isinstance(name, str) and name.isidentifier() and name.isascii() and name not in _jinja_bits.JINJA_KEYWORDS:

        return



    if isinstance(name, (str, int, float, bool, type(None))):

        key_description = f'name {str(name)!r}'                                           

    else:

        key_description = 'name'



    if not isinstance(name, str):

        key_description += f' of type {native_type_name(name)!r}'                                             



    raise AnsibleError(

        message=f'Invalid variable {key_description}.',

        help_text='Variable names must be strings starting with a letter or underscore character, and contain only letters, numbers and underscores.',

        obj=name,

    )





def transform_to_native_types(

    value: object,

    redact: bool = True,

) -> t.Any:

    

    avv = _json.AnsibleVariableVisitor(

        convert_mapping_to_dict=True,

        convert_sequence_to_list=True,

        convert_custom_scalars=True,

        convert_to_native_values=True,

        apply_transforms=True,

        visit_keys=True,                                       

        encrypted_string_behavior=_json.EncryptedStringBehavior.REDACT if redact else _json.EncryptedStringBehavior.DECRYPT,

    )



    return avv.visit(value)

