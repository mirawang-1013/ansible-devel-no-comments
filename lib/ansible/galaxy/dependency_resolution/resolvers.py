                       

                                           

                                                                                            

"""Requirement resolver implementations."""



from __future__ import annotations



try:

    from resolvelib import Resolver

except ImportError:

    class Resolver:                          

        pass





class CollectionDependencyResolver(Resolver):

    

