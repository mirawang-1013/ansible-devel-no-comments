                                  

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



                                             

from __future__ import annotations



from ansible._internal._datatag._tags import TrustedAsTemplate

from ansible.utils.vars import combine_vars





def sort_groups(groups):

    return sorted(groups, key=lambda g: (g.depth, g.priority, g.name))





def get_group_vars(groups):

    

    results = {}

    for group in sort_groups(groups):

        results = combine_vars(results, group.get_vars())



    return results





def remove_trust(value: str) -> str:

    

    return TrustedAsTemplate.untag(value)

