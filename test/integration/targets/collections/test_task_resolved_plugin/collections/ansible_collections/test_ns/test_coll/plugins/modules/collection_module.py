                 

                       



                                                                                            



from __future__ import annotations



DOCUMENTATION = """
---
module: collection_module
short_description: A module to test a task's resolved action name.
description: A module to test a task's resolved action name.
options: {}
author: Ansible Core Team
notes:
  - Supports C(check_mode).
"""



from ansible.module_utils.basic import AnsibleModule





def main():

    module = AnsibleModule(supports_check_mode=True, argument_spec={})

    module.exit_json(changed=False)





if __name__ == '__main__':

    main()

