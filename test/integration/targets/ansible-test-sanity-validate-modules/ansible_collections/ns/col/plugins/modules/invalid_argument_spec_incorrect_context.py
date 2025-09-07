                 

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
module: invalid_argument_spec_incorrect_context
short_description: Invalid argument spec incorrect context schema test module
description: Invalid argument spec incorrect context schema test module
author:
  - Ansible Core Team
options:
  foo:
    description: foo
    type: str
"""



EXAMPLES = """#"""

RETURN = """"""



from ansible.module_utils.basic import AnsibleModule





def main():

    AnsibleModule(

        argument_spec=dict(

            foo=dict(

                type='str',

                context='bar',

            ),

        ),

    )





if __name__ == '__main__':

    main()

