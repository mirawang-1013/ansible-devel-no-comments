



from __future__ import annotations



import abc



from .. import (

    PathProvider,

)





class SourceProvider(PathProvider):

    



    @abc.abstractmethod

    def get_paths(self, path: str) -> list[str]:

        

