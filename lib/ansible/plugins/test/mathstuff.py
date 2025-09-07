                        

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import math





def issubset(a, b):

    return set(a) <= set(b)





def issuperset(a, b):

    return set(a) >= set(b)





def isnotanumber(x):

    try:

        return math.isnan(x)

    except TypeError:

        return False





def contains(seq, value):

    

    return value in seq





class TestModule:

    



    def tests(self):

        return {

                        

            'subset': issubset,

            'issubset': issubset,

            'superset': issuperset,

            'issuperset': issuperset,

            'contains': contains,



                     

            'nan': isnotanumber,

            'isnan': isnotanumber,

        }

