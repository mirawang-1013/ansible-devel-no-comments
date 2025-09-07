                 

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
module: bad
short_description: Bad test module
description: Bad test module.
author:
  - Ansible Core Team
"""



EXAMPLES = """
- bad:
"""



RETURN = """"""



from ansible.module_utils.basic import AnsibleModule

from ansible import constants                                                                                                 





def main():

    module = AnsibleModule(

        argument_spec=dict(),

    )



    module.exit_json()





if __name__ == '__main__':

    main()

