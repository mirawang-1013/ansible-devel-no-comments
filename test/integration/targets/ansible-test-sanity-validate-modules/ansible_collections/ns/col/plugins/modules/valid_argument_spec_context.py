                 

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
module: valid_argument_spec_context
short_description: Valid argument spec context schema test module
description: Valid argument spec context schema test module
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

                context=dict(

                    extra_key='bar',

                ),

            ),

        ),

    )





if __name__ == '__main__':

    main()

