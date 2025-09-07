

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
name: deprecated
short_description: lookup
description: Lookup.
author:
  - Ansible Core Team
"""



EXAMPLES = """#"""

RETURN = """#"""



import ansible.utils.display

import ansible.module_utils.common.warnings



from ansible.module_utils import datatag

from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.basic import AnsibleModule as AliasedAnsibleModule

from ansible.module_utils.basic import deprecate

from ansible.module_utils.common import warnings

from ansible.module_utils.common.warnings import deprecate as basic_deprecate

from ansible.module_utils.datatag import deprecate_value

from ansible.plugins.lookup import LookupBase

from ansible.utils import display as x_display

from ansible.utils.display import Display as XDisplay

from ansible.utils.display import _display



global_display = XDisplay()

other_global_display = x_display.Display()

foreign_global_display = x_display._display



                                                                                                               

 

 

 

 

 

 





class LookupModule(LookupBase):

    def run(self, **kwargs):

        return []





class MyModule(AnsibleModule):

    



    do_deprecated = global_display.deprecated



    def my_method(self) -> None:

        



        self.deprecate('', version='2.0.0', collection_name='ns.col')





def give_me_a_func():

    return global_display.deprecated





def do_stuff() -> None:

    

    d1 = x_display.Display()

    d2 = XDisplay()



    MyModule.do_deprecated('', version='2.0.0', collection_name='ns.col')

    basic_deprecate('', version='2.0.0', collection_name='ns.col')

    ansible.utils.display._display.deprecated('', version='2.0.0', collection_name='ns.col')

    d1.deprecated('', version='2.0.0', collection_name='ns.col')

    d2.deprecated('', version='2.0.0', collection_name='ns.col')

    x_display.Display().deprecated('', version='2.0.0', collection_name='ns.col')

    XDisplay().deprecated('', version='2.0.0', collection_name='ns.col')

    warnings.deprecate('', version='2.0.0', collection_name='ns.col')

    deprecate('', version='2.0.0', collection_name='ns.col')

    datatag.deprecate_value("thing", '', collection_name='ns.col', version='2.0.0')

    deprecate_value("thing", '', collection_name='ns.col', version='2.0.0')

    global_display.deprecated('', version='2.0.0', collection_name='ns.col')

    other_global_display.deprecated('', version='2.0.0', collection_name='ns.col')

    foreign_global_display.deprecated('', version='2.0.0', collection_name='ns.col')

    _display.deprecated('', version='2.0.0', collection_name='ns.col')

    give_me_a_func()("hello")                



                                                                    

    a_msg = 'message not checked'

    a_date = 'date not checked'

    a_version = 'version not checked'

    a_collection_name = 'mismatched'

    _display.deprecated(msg=a_msg, date=a_date, version=a_version, collection_name=a_collection_name)



    wrapper = MyWrapper(AnsibleModule({}))

    wrapper.module.deprecate('', version='2.0.0', collection_name='ns.col')



    wrapper = MyAliasedWrapper(AnsibleModule({}))

    wrapper.module.deprecate('', version='2.0.0', collection_name='ns.col')



    wrapper = MyOtherWrapper(AnsibleModule({}))

    wrapper.module.deprecate('', version='2.0.0', collection_name='ns.col')



    wrapper = MyOtherAliasedWrapper(AnsibleModule({}))

    wrapper.module.deprecate('', version='2.0.0', collection_name='ns.col')



    wrapper = MyTypeCommentWrapper(AnsibleModule({}))

    wrapper.module.deprecate('', version='2.0.0', collection_name='ns.col')





class MyWrapper:

    def __init__(self, thing) -> None:

        self.module: AnsibleModule = thing





class MyAliasedWrapper:

    def __init__(self, thing) -> None:

        self.module: AliasedAnsibleModule = thing





class MyOtherWrapper:

    def __init__(self, thing: AnsibleModule) -> None:

        self.module = thing





class MyOtherAliasedWrapper:

    def __init__(self, thing: AliasedAnsibleModule) -> None:

        self.module = thing





class MyTypeCommentWrapper:

    def __init__(self, thing) -> None:

        self.module = thing                       

