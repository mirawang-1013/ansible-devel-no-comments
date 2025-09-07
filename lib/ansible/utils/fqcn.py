                                            

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations





def add_internal_fqcns(names):

    

    result = []

    for name in names:

        result.append(name)

        if '.' not in name:

            result.append('ansible.builtin.%s' % name)

            result.append('ansible.legacy.%s' % name)

    return result

