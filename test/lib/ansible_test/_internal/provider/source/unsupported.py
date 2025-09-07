



from __future__ import annotations



from . import (

    SourceProvider,

)





class UnsupportedSource(SourceProvider):

    



    sequence = 0                               



    @staticmethod

    def is_content_root(path: str) -> bool:

        

        return False



    def get_paths(self, path: str) -> list[str]:

        

        return []

