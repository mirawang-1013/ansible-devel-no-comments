                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.playbook.attribute import FieldAttribute

from ansible.utils.display import Display



display = Display()





class Conditional:

    



    when = FieldAttribute(isa='list', default=list, extend=True, prepend=True)



    def __init__(self, *args, **kwargs):

        super().__init__()



    def _validate_when(self, attr, name, value):

        if not isinstance(value, list):

            setattr(self, name, [value])

