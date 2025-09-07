                                                     

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.module_utils.common.text.converters import to_text





__all__ = ('unicode_wrap',)





def unicode_wrap(func, *args, **kwargs):

    

    return to_text(func(*args, **kwargs), nonstring='passthru')

