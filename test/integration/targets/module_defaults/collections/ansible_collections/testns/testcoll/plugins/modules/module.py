                       



                                      

                                                                                            



from __future__ import annotations





DOCUMENTATION = r"""
---
module: module
short_description: module to test module_defaults
description: module to test module_defaults
version_added: '2.13'
"""



EXAMPLES = r"""
"""



from ansible.module_utils.basic import AnsibleModule





def main():

    module = AnsibleModule(

        argument_spec=dict(

            action_option=dict(type=bool),

        ),

        supports_check_mode=True

    )

    module.exit_json(action_option=module.params['action_option'])





if __name__ == '__main__':

    main()

