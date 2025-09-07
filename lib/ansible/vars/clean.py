                                    

                                                                                            



from __future__ import annotations



import os

import re



from collections.abc import MutableMapping, MutableSequence



from ansible import constants as C

from ansible.errors import AnsibleError

from ansible.plugins.loader import connection_loader

from ansible.utils.display import Display



display = Display()





def module_response_deepcopy(v):

    

    if isinstance(v, dict):

        ret = v.copy()

        items = ret.items()

    elif isinstance(v, list):

        ret = v[:]

        items = enumerate(ret)

    else:

        return v



    for key, value in items:

        if isinstance(value, (dict, list)):

            ret[key] = module_response_deepcopy(value)

        else:

            ret[key] = value



    return ret





def strip_internal_keys(dirty, exceptions=None):

                                                                                                   



    if exceptions is None:

        exceptions = tuple()



    if isinstance(dirty, MutableSequence):



        for element in dirty:

            if isinstance(element, (MutableMapping, MutableSequence)):

                strip_internal_keys(element, exceptions=exceptions)



    elif isinstance(dirty, MutableMapping):



                                                                

        for k in list(dirty.keys()):

            if isinstance(k, str):

                if k.startswith('_ansible_') and k not in exceptions:

                    del dirty[k]

                    continue



            if isinstance(dirty[k], (MutableMapping, MutableSequence)):

                strip_internal_keys(dirty[k], exceptions=exceptions)

    else:

        raise AnsibleError("Cannot strip invalid keys from %s" % type(dirty))



    return dirty





def remove_internal_keys(data):

    

    for key in list(data.keys()):

        if (key.startswith('_ansible_') and key != '_ansible_parsed') or key in C.INTERNAL_RESULT_KEYS:

            display.warning("Removed unexpected internal key in module return: %s = %s" % (key, data[key]))

            del data[key]



                                    

    for key in ['warnings', 'deprecations']:

        if key in data and not data[key]:

            del data[key]



                                                                       

    for key in list(data.get('ansible_facts', {}).keys()):

        if key.startswith('discovered_interpreter_') or key.startswith('ansible_discovered_interpreter_'):

            del data['ansible_facts'][key]





def clean_facts(facts):

    

    data = module_response_deepcopy(facts)



    remove_keys = set()

    fact_keys = set(data.keys())

                                                                

                                       

                                                                    

    for magic_var in C.MAGIC_VARIABLE_MAPPING:

        remove_keys.update(fact_keys.intersection(C.MAGIC_VARIABLE_MAPPING[magic_var]))



                                   

    remove_keys.update(fact_keys.intersection(C.COMMON_CONNECTION_VARS))



                                                        

    for conn_path in connection_loader.all(path_only=True):

        conn_name = os.path.splitext(os.path.basename(conn_path))[0]

        re_key = re.compile('^ansible_%s_' % re.escape(conn_name))

        for fact_key in fact_keys:

                                                                                                                     

            if (re_key.match(fact_key) and not fact_key.endswith(('_bridge', '_gwbridge'))) or fact_key.startswith('ansible_become_'):

                remove_keys.add(fact_key)



                            

    for hard in C.RESTRICTED_RESULT_KEYS + C.INTERNAL_RESULT_KEYS:

        if hard in fact_keys:

            remove_keys.add(hard)



                                                       

    re_interp = re.compile('^ansible_.*_interpreter$')

    for fact_key in fact_keys:

        if re_interp.match(fact_key):

            remove_keys.add(fact_key)

                                                    

    for r_key in remove_keys:

        if not r_key.startswith('ansible_ssh_host_key_'):

            display.warning("Removed restricted key from module data: %s" % (r_key))

            del data[r_key]



    return strip_internal_keys(data)





def namespace_facts(facts):

    

    deprefixed = {}

    for k in facts:

        if k.startswith('ansible_') and k not in ('ansible_local',):

            deprefixed[k[8:]] = module_response_deepcopy(facts[k])

        else:

            deprefixed[k] = module_response_deepcopy(facts[k])



    return {'ansible_facts': deprefixed}

