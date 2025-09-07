                                                                

                                                                            

                                                                                

                                                                            

                       

 

                       

 

                                                                                  

                                                               

 

                                                                     

                                                                    

                                                                                

                                                                                

                                                             

 

                                                                                 

                                                                               

                                                                                    

                                                                                            

                                                                                          

                                                                                         

                                                                                          

                                                                                      

                                                                          

 

from __future__ import annotations





class FactNamespace:

    def __init__(self, namespace_name):

        self.namespace_name = namespace_name



    def transform(self, name):

        

        return name



    def _underscore(self, name):

        return name.replace('-', '_')





class PrefixFactNamespace(FactNamespace):

    def __init__(self, namespace_name, prefix=None):

        super(PrefixFactNamespace, self).__init__(namespace_name)

        self.prefix = prefix



    def transform(self, name):

        new_name = self._underscore(name)

        return '%s%s' % (self.prefix, new_name)

