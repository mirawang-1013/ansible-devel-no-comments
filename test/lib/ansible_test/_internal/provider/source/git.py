



from __future__ import annotations



import os



from ...git import (

    Git,

)



from ...encoding import (

    to_bytes,

)



from ...util import (

    SubprocessError,

)



from . import (

    SourceProvider,

)





class GitSource(SourceProvider):

    



    @staticmethod

    def is_content_root(path: str) -> bool:

        

        return os.path.exists(os.path.join(path, '.git'))



    def get_paths(self, path: str) -> list[str]:

        

        paths = self.__get_paths(path)



        try:

            submodule_paths = Git(path).get_submodule_paths()

        except SubprocessError:

            if path == self.root:

                raise



                                                                                                                    

                                                                         

                                                

                                                                                             

                                                                                                                       

            rel_path = os.path.relpath(path, self.root) + os.path.sep



            submodule_paths = Git(self.root).get_submodule_paths()

            submodule_paths = [os.path.relpath(p, rel_path) for p in submodule_paths if p.startswith(rel_path)]



        for submodule_path in submodule_paths:

            paths.extend(os.path.join(submodule_path, p) for p in self.__get_paths(os.path.join(path, submodule_path)))



                                                            

        paths = [p for p in paths if p not in submodule_paths]



        return paths



    @staticmethod

    def __get_paths(path: str) -> list[str]:

        

        git = Git(path)

        paths = git.get_file_names(['--cached', '--others', '--exclude-standard'])

        deleted_paths = git.get_file_names(['--deleted'])

        paths = sorted(set(paths) - set(deleted_paths))



                                                                                                            

        paths = [path + os.path.sep if os.path.isdir(to_bytes(path)) else path for path in paths]



        return paths

