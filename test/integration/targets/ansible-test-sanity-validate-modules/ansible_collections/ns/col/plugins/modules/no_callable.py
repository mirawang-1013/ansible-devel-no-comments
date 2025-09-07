                 

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
module: no_callable
short_description: No callale test module
description: No callable test module.
author:
  - Ansible Core Team
"""



EXAMPLES = """#"""

RETURN = """"""



from ansible.module_utils.basic import AnsibleModule





if __name__ == '__main__':

    module = AnsibleModule(argument_spec=dict())

    module.exit_json()

