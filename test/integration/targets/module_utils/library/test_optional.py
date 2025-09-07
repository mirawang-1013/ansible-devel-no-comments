                 

                                                                           

                 

                                   

from __future__ import annotations



from ansible.module_utils.basic import AnsibleModule



                                                                                   

_private_false = False

_private_true = True



                                                                                                                       

                                                                                



                                                   

try:

    from ansible.module_utils.urls import fetch_url as yep1

except ImportError:

    yep1 = None



try:

    import ansible.module_utils.common.text.converters as yep2

except ImportError:

    yep2 = None



try:

                                             

    from ansible_collections.testns.testcoll.plugins.module_utils.legit import importme as yep3

except ImportError:

    yep3 = None



                                                                                                          

try:

    from ansible.module_utils.bogus import fromnope1

except ImportError:

    fromnope1 = None



if _private_false:

    from ansible.module_utils.alsobogus import fromnope2

else:

    fromnope2 = None



try:

    import ansible.module_utils.verybogus

    nope1 = ansible.module_utils.verybogus

except ImportError:

    nope1 = None



                                                                                             

try:

    if _private_true:

        if _private_true:

            if _private_true:

                if _private_true:

                    try:

                        import ansible.module_utils.stillbogus as nope2

                    except ImportError:

                        raise

except ImportError:

    nope2 = None



try:

                                                                     

    from ansible_collections.testns.testcoll.plugins.module_utils.bogus import collnope1

except ImportError:

    collnope1 = None



try:

                                             

    from ansible_collections.bogusns.boguscoll.plugins.module_utils.bogus import collnope2

except ImportError:

    collnope2 = None



module = AnsibleModule(argument_spec={})



if not all([yep1, yep2, yep3]):

    module.fail_json(msg='one or more existing optional imports did not resolve')



if any([fromnope1, fromnope2, nope1, nope2, collnope1, collnope2]):

    module.fail_json(msg='one or more missing optional imports resolved unexpectedly')



module.exit_json(msg='all missing optional imports behaved as expected')

