from __future__ import annotations



from ansible.module_utils.datatag import deprecator_from_collection_name

from ansible.module_utils.common.warnings import deprecate



                                                                                                               

 

 

 

 

 

 

 

 





def do_stuff() -> None:

    deprecator = deprecator_from_collection_name('ns.col')



                                                                       

    deprecate(msg='ansible-deprecated-no-version', collection_name='ns.col')

                                                                               

    deprecate(msg='collection-deprecated-version', collection_name='ns.col', version='1.0.0')

    deprecate(msg='collection-invalid-deprecated-version', collection_name='ns.col', version='not-a-version')

                                                                                

    deprecate(msg='wrong-collection-deprecated', collection_name='ns.wrong', version='3.0.0')

    deprecate(msg='ansible-expired-deprecated-date', collection_name='ns.col', date='2000-01-01')

    deprecate(msg='ansible-invalid-deprecated-date', collection_name='ns.col', date='not-a-date')

    deprecate(msg='ansible-deprecated-both-version-and-date', collection_name='ns.col', version='3.0.0', date='2099-01-01')

    deprecate(msg='removal-version-must-be-major', collection_name='ns.col', version='3.1.0')

                                                                                  

                                                                                         

                                                                                             

    deprecate(msg='ansible-deprecated-both-collection-name-and-deprecator', collection_name='ns.col', deprecator=deprecator, version='3.0.0')

