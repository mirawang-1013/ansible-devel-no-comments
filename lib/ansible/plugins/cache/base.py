                              

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



                                                                                 

from ansible.plugins.cache import BaseCacheModule, BaseFileCacheModule                                 



from ansible.utils.display import Display as _Display



_Display().deprecated(

    msg="The `ansible.plugins.cache.base` Python module is deprecated.",

    help_text="Import from `ansible.plugins.cache` instead.",

    version="2.23",

)

