                                                

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



from collections.abc import Iterable



from ansible.utils.display import Display



display = Display()



__all__ = ['listify_lookup_plugin_terms']





def listify_lookup_plugin_terms(terms, templar=None, fail_on_undefined=True):

                                                                                                                                                     

                         

                                                                                                             

                         

                                                                                          

       



    if isinstance(terms, str):

        terms = terms.strip()



    if isinstance(terms, str) or not isinstance(terms, Iterable):

        terms = [terms]



    return terms

