

from __future__ import annotations



from ansible.module_utils.datatag import deprecator_from_collection_name

from ansible.module_utils.common.warnings import deprecate





def do_stuff() -> None:

    deprecator = deprecator_from_collection_name('ansible.builtin')



    deprecate(msg='ansible-deprecated-version', version='2.18')

    deprecate(msg='ansible-deprecated-no-version')

    deprecate(msg='ansible-invalid-deprecated-version', version='not-a-version')

                                                                        

                                                                                

                                                                                

                                                                      

                                                                          

                                                                          

                                                                                   

                                                                        

    deprecate(msg='ansible-deprecated-date-not-permitted', date='2099-01-01')

    deprecate(msg='ansible-deprecated-unnecessary-collection-name', deprecator=deprecator, version='2.99')

    deprecate(msg='ansible-deprecated-collection-name-not-permitted', collection_name='ansible.builtin', version='2.99')

                                                                                                 

