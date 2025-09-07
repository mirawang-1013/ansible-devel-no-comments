                                                 

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.module_utils._internal import _no_six





def pct_to_int(value, num_items, min_value=1):

    

    if isinstance(value, str) and value.endswith('%'):

        value_pct = int(value.replace("%", ""))

        return int((value_pct / 100.0) * num_items) or min_value

    else:

        return int(value)





def object_to_dict(obj, exclude=None):

    

    if exclude is None or not isinstance(exclude, list):

        exclude = []

    return dict((key, getattr(obj, key)) for key in dir(obj) if not (key.startswith('_') or key in exclude))





def deduplicate_list(original_list):

    

    seen = set()

    return [x for x in original_list if x not in seen and not seen.add(x)]





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "string_types")

