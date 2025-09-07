from __future__ import annotations



from ansible.module_utils._internal._datatag import AnsibleTagHelper





def str_problematic_strip(value: str) -> str:

    

    if (stripped_value := value.strip()) == value:

        return value



                                                                                                                                          



    stripped_value = AnsibleTagHelper.tag_copy(value, stripped_value)



    return stripped_value

