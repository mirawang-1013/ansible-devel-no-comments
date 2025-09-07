                       

                                           

                                                                                            

"""Dependency resolution exceptions."""



from __future__ import annotations



try:

    from resolvelib.resolvers import (                                 

        ResolutionImpossible as CollectionDependencyResolutionImpossible,

        InconsistentCandidate as CollectionDependencyInconsistentCandidate,

    )

except ImportError:

    class CollectionDependencyResolutionImpossible(Exception):                          

        pass



    class CollectionDependencyInconsistentCandidate(Exception):                          

        pass

