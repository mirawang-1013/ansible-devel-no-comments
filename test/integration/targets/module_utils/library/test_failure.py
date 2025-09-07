                 

from __future__ import annotations



results = {}

                                   

                  

                                 

from ansible.module_utils.zebra import foo4



results['zebra'] = foo4.data



from ansible.module_utils.basic import AnsibleModule

AnsibleModule(argument_spec=dict()).exit_json(**results)

