                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import os

import typing as t



from ansible.parsing.dataloader import DataLoader

from ansible.module_utils.common.text.converters import to_bytes, to_text

from ansible._internal._datatag._tags import TrustedAsTemplate





class DictDataLoader(DataLoader):



    def __init__(self, file_mapping=None):

        file_mapping = {} if file_mapping is None else file_mapping

        assert isinstance(file_mapping, dict)



        super(DictDataLoader, self).__init__()



        self._file_mapping = file_mapping

        self._build_known_directories()

        self._vault_secrets = None



    def load_from_file(self, file_name: str, cache='all', unsafe: bool = False, json_only: bool = False, trusted_as_template: bool = False) -> t.Any:

        data = None

        path = to_text(file_name)



        if path in self._file_mapping:

            abs_path = os.path.join(self.get_basedir(), path)

            data = self.load(self._file_mapping[path], abs_path, json_only=json_only)



            if trusted_as_template:

                data = TrustedAsTemplate().tag(data)



        return data



                                                                                        

                                                   

    def _get_file_contents(self, file_name):

        return to_bytes(self._file_mapping[file_name]), False



    def path_exists(self, path):

        path = to_text(path)

        return path in self._file_mapping or path in self._known_directories



    def is_file(self, path):

        path = to_text(path)

        return path in self._file_mapping



    def is_directory(self, path):

        path = to_text(path)

        return path in self._known_directories



    def list_directory(self, path):

        ret = []

        path = to_text(path)

        for x in (list(self._file_mapping.keys()) + self._known_directories):

            if x.startswith(path):

                if os.path.dirname(x) == path:

                    ret.append(os.path.basename(x))

        return ret



    def is_executable(self, path):

                                                                    

        return False



    def _add_known_directory(self, directory):

        if directory not in self._known_directories:

            self._known_directories.append(directory)



    def _build_known_directories(self):

        self._known_directories = []

        for path in self._file_mapping:

            dirname = os.path.dirname(path)

            while dirname not in ('/', ''):

                self._add_known_directory(dirname)

                dirname = os.path.dirname(dirname)



    def get_basedir(self):

        return os.getcwd()



    def set_vault_secrets(self, vault_secrets):

        self._vault_secrets = vault_secrets

