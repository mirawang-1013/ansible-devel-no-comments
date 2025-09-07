                                                   

                       

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

 



from __future__ import annotations



from ansible.module_utils.facts.system.user import UserFactCollector



import os





def test_logname():

    

    collector = UserFactCollector()



    unmodified_facts = collector.collect()

                                                                   

                   

    os.environ["LOGNAME"] = "NONEXISTINGUSERDONTEXISTPLEASE"

    modified_facts = collector.collect()



                                                       

    assert unmodified_facts['user_id'] != modified_facts['user_id']

                             

    assert unmodified_facts['user_uid'] == modified_facts['user_uid']

