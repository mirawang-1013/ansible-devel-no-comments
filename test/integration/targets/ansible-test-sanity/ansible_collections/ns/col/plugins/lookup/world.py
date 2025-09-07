                                                                                            



from __future__ import annotations



DOCUMENTATION = """
name: world
short_description: World lookup
description: A world lookup.
author:
  - Ansible Core Team
"""



EXAMPLES = """
- debug:
    msg: "{{ lookup('ns.col.world') }}"
"""



RETURN = """ # """



from ansible.plugins.lookup import LookupBase

from ansible import constants                                 





class LookupModule(LookupBase):

    def run(self, terms, variables, **kwargs):

        self.set_options(var_options=variables, direct=kwargs)



        return terms

