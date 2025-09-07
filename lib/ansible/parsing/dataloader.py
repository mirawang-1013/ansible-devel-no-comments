                                                          

                                      

                                                                                            



from __future__ import annotations

from __future__ import annotations



import copy

import os

import os.path

import pathlib

import re

import tempfile

import typing as t



from ansible import constants as C

from ansible.errors import AnsibleFileNotFound, AnsibleParserError

from ansible._internal._errors import _error_utils

from ansible.module_utils.basic import is_executable

from ansible._internal._datatag._tags import Origin, TrustedAsTemplate, SourceWasEncrypted

from ansible.module_utils._internal._datatag import AnsibleTagHelper

from ansible.module_utils.common.text.converters import to_bytes, to_native, to_text

from ansible.parsing.quoting import unquote

from ansible.parsing.utils.yaml import from_yaml

from ansible.parsing.vault import VaultLib, is_encrypted, is_encrypted_file, PromptVaultSecret

from ansible.utils.path import unfrackpath

from ansible.utils.display import Display



display = Display()





                                                                         

                                                                                                   

RE_TASKS = re.compile(u'(?:^|%s)+tasks%s?$' % (os.path.sep, os.path.sep))





class DataLoader:



    



    def __init__(self):



        self._basedir = '.'



                                                                               

                                

        self._FILE_CACHE = dict()



                                                                                       

                                                                                        

                                                       

        self._tempfiles = set()



                                                           

                                                                         

                                     

        self._vaults = {}

        self._vault = VaultLib()

        self.set_vault_secrets(None)



                                                                                           

    def set_vault_secrets(self, vault_secrets: list[tuple[str, PromptVaultSecret]] | None) -> None:

        self._vault.secrets = vault_secrets



    def load(

            self,

            data: str,

            file_name: str | None = None,                                                                              

            show_content: bool = True,                                                                                                 

            json_only: bool = False,

    ) -> t.Any:

        

        with _error_utils.RedactAnnotatedSourceContext.when(not show_content):

            return from_yaml(data=data, file_name=file_name, json_only=json_only)



    def load_from_file(self, file_name: str, cache: str = 'all', unsafe: bool = False, json_only: bool = False, trusted_as_template: bool = False) -> t.Any:

        



                               

        file_name = self.path_dwim(file_name)



                                   

        display.debug("Loading data from %s" % file_name)



                                                                                

        if cache != 'none' and file_name in self._FILE_CACHE:

            parsed_data = self._FILE_CACHE[file_name]

        else:

            file_data = self.get_text_file_contents(file_name)



            if trusted_as_template:

                file_data = TrustedAsTemplate().tag(file_data)



            parsed_data = self.load(data=file_data, file_name=file_name, json_only=json_only)



                                                                                                          

                                                                                           

            if SourceWasEncrypted.is_tagged_on(file_data):

                parsed_data = SourceWasEncrypted().tag(parsed_data)



                                                                             

            if cache == 'all':

                self._FILE_CACHE[file_name] = parsed_data

            elif cache == 'vaulted' and SourceWasEncrypted.is_tagged_on(file_data):

                self._FILE_CACHE[file_name] = parsed_data



                                                                   

        if unsafe:

            return parsed_data

        else:

            return copy.deepcopy(parsed_data)



    def path_exists(self, path: str) -> bool:

        path = self.path_dwim(path)

        return os.path.exists(to_bytes(path, errors='surrogate_or_strict'))



    def is_file(self, path: str) -> bool:

        path = self.path_dwim(path)

        return os.path.isfile(to_bytes(path, errors='surrogate_or_strict')) or path == os.devnull



    def is_directory(self, path: str) -> bool:

        path = self.path_dwim(path)

        return os.path.isdir(to_bytes(path, errors='surrogate_or_strict'))



    def list_directory(self, path: str) -> list[str]:

        path = self.path_dwim(path)

        return os.listdir(path)



    def is_executable(self, path: str) -> bool:

        

        path = self.path_dwim(path)

        return is_executable(path)



    def _decrypt_if_vault_data(self, b_data: bytes) -> tuple[bytes, bool]:

        



        if encrypted_source := is_encrypted(b_data):

            b_data = self._vault.decrypt(b_data)



        return b_data, not encrypted_source



    def get_text_file_contents(self, file_name: str, encoding: str | None = None) -> str:

        

        bytes_content, source_was_plaintext = self._get_file_contents(file_name)



        if encoding is None:

            encoding = 'utf-8'

            help_text = 'This file must be UTF-8 encoded.'

        else:

            help_text = 'Ensure the correct encoding was specified.'



        try:

            str_content = bytes_content.decode(encoding=encoding, errors='strict')

        except UnicodeDecodeError:

            str_content = bytes_content.decode(encoding=encoding, errors='surrogateescape')



            display.deprecated(

                msg=f"File {file_name!r} could not be decoded as {encoding!r}. Invalid content has been escaped.",

                version="2.23",

                                                                                          

                help_text=help_text,

            )



        if not source_was_plaintext:

            str_content = SourceWasEncrypted().tag(str_content)



        return AnsibleTagHelper.tag_copy(bytes_content, str_content)



    def _get_file_contents(self, file_name: str) -> tuple[bytes, bool]:

        

        if not file_name or not isinstance(file_name, str):

            raise TypeError(f"Invalid filename {file_name!r}.")



        file_name = self.path_dwim(file_name)



        try:

            data = pathlib.Path(file_name).read_bytes()

        except FileNotFoundError as ex:

                                                                 

            raise AnsibleFileNotFound("Unable to retrieve file contents.", file_name=file_name) from ex

        except OSError as ex:

            raise AnsibleParserError(f"An error occurred while trying to read the file {file_name!r}.") from ex



        data = Origin(path=file_name).tag(data)



        return self._decrypt_if_vault_data(data)



    def get_basedir(self) -> str:

        

        return self._basedir



    def set_basedir(self, basedir: str) -> None:

        



        if basedir is not None:

            self._basedir = to_text(basedir)



    def path_dwim(self, given: str) -> str:

        



        given = to_text(given, errors='surrogate_or_strict')

        given = unquote(given)



        if given.startswith(to_text(os.path.sep)) or given.startswith(u'~'):

            path = given

        else:

            basedir = to_text(self._basedir, errors='surrogate_or_strict')

            path = os.path.join(basedir, given)



        return unfrackpath(path, follow=False)



    def _is_role(self, path: str) -> bool:

        



        b_path = to_bytes(path, errors='surrogate_or_strict')

        b_path_dirname = os.path.dirname(b_path)

        b_upath = to_bytes(unfrackpath(path, follow=False), errors='surrogate_or_strict')



        untasked_paths = (

            os.path.join(b_path, b'main.yml'),

            os.path.join(b_path, b'main.yaml'),

            os.path.join(b_path, b'main'),

        )

        tasked_paths = (

            os.path.join(b_upath, b'tasks/main.yml'),

            os.path.join(b_upath, b'tasks/main.yaml'),

            os.path.join(b_upath, b'tasks/main'),

            os.path.join(b_upath, b'meta/main.yml'),

            os.path.join(b_upath, b'meta/main.yaml'),

            os.path.join(b_upath, b'meta/main'),

            os.path.join(b_path_dirname, b'tasks/main.yml'),

            os.path.join(b_path_dirname, b'tasks/main.yaml'),

            os.path.join(b_path_dirname, b'tasks/main'),

            os.path.join(b_path_dirname, b'meta/main.yml'),

            os.path.join(b_path_dirname, b'meta/main.yaml'),

            os.path.join(b_path_dirname, b'meta/main'),

        )



        exists_untasked = map(os.path.exists, untasked_paths)

        exists_tasked = map(os.path.exists, tasked_paths)

        if RE_TASKS.search(path) and any(exists_untasked) or any(exists_tasked):

            return True



        return False



    def path_dwim_relative(self, path: str, dirname: str, source: str, is_role: bool = False) -> str:

        



        search = []

        source = to_text(source, errors='surrogate_or_strict')



                                                              

        if source.startswith(to_text(os.path.sep)) or source.startswith(u'~'):

            search.append(unfrackpath(source, follow=False))

        else:

                                                                            

            search.append(os.path.join(path, dirname, source))

            basedir = unfrackpath(path, follow=False)



                                                                                                        

            if not is_role:

                is_role = self._is_role(path)



            if is_role and RE_TASKS.search(path):

                basedir = unfrackpath(os.path.dirname(path), follow=False)



            cur_basedir = self._basedir

            self.set_basedir(basedir)

                                                                                     

            search.append(unfrackpath(os.path.join(basedir, dirname, source), follow=False))

            self.set_basedir(cur_basedir)



            if is_role and not source.endswith(dirname):

                                                      

                search.append(unfrackpath(os.path.join(basedir, 'tasks', source), follow=False))



                                                                                              

            search.append(unfrackpath(os.path.join(dirname, source), follow=False))



                                                            

            search.append(unfrackpath(os.path.join(basedir, source), follow=False))



                                                                 

            search.append(self.path_dwim(os.path.join(dirname, source)))



                                                      

            search.append(self.path_dwim(source))



        for candidate in search:

            if os.path.exists(to_bytes(candidate, errors='surrogate_or_strict')):

                break



        return candidate



    def path_dwim_relative_stack(self, paths: list[str], dirname: str, source: str, is_role: bool = False) -> str:

        

        b_dirname = to_bytes(dirname, errors='surrogate_or_strict')

        b_source = to_bytes(source, errors='surrogate_or_strict')



        result = None

        search = []

        if source is None:

            display.warning('Invalid request to find a file that matches a "null" value')

        elif source and (source.startswith('~') or source.startswith(os.path.sep)):

                                                                                     

            test_path = unfrackpath(b_source, follow=False)

            if os.path.exists(to_bytes(test_path, errors='surrogate_or_strict')):

                result = test_path

        else:

            display.debug(u'evaluation_path:\n\t%s' % '\n\t'.join(paths))

            for path in paths:

                upath = unfrackpath(path, follow=False)

                b_upath = to_bytes(upath, errors='surrogate_or_strict')

                b_pb_base_dir = os.path.dirname(b_upath)



                                                                                          

                if (is_role or self._is_role(path)) and b_pb_base_dir.endswith(b'/tasks'):

                    search.append(os.path.join(os.path.dirname(b_pb_base_dir), b_dirname, b_source))

                    search.append(os.path.join(b_pb_base_dir, b_source))

                                                                         

                if b_source.split(b'/')[0] != dirname:

                    search.append(os.path.join(b_upath, b_dirname, b_source))

                search.append(os.path.join(b_upath, b_source))



                                                  

                                                                     

            if b_source.split(b'/')[0] != dirname:

                search.append(os.path.join(to_bytes(self.get_basedir(), errors='surrogate_or_strict'), b_dirname, b_source))

            search.append(os.path.join(to_bytes(self.get_basedir(), errors='surrogate_or_strict'), b_source))



            display.debug(u'search_path:\n\t%s' % to_text(b'\n\t'.join(search)))

            for b_candidate in search:

                display.vvvvv(u'looking for "%s" at "%s"' % (source, to_text(b_candidate)))

                if os.path.exists(b_candidate):

                    result = to_text(b_candidate)

                    break



        if result is None:

            raise AnsibleFileNotFound(file_name=source, paths=[to_native(p) for p in search])



        return result



    def _create_content_tempfile(self, content: str | bytes) -> str:

        

        fd, content_tempfile = tempfile.mkstemp(dir=C.DEFAULT_LOCAL_TMP)

        f = os.fdopen(fd, 'wb')

        content = to_bytes(content)

        try:

            f.write(content)

        except Exception as err:

            os.remove(content_tempfile)

            raise Exception(err)

        finally:

            f.close()

        return content_tempfile



    def get_real_file(self, file_path: str, decrypt: bool = True) -> str:

        



        if not file_path or not isinstance(file_path, (bytes, str)):

            raise AnsibleParserError("Invalid filename: '%s'" % to_native(file_path))



        b_file_path = to_bytes(file_path, errors='surrogate_or_strict')

        if not self.path_exists(b_file_path) or not self.is_file(b_file_path):

            raise AnsibleFileNotFound(file_name=file_path)



        real_path = self.path_dwim(file_path)



        try:

            if decrypt:

                with open(to_bytes(real_path), 'rb') as f:

                                                                             

                                                                                 

                            

                    if is_encrypted_file(f):

                                                                                 

                                                                                   

                                                                               

                        data = Origin(path=real_path).tag(f.read())

                        if not self._vault.secrets:

                            raise AnsibleParserError("A vault password or secret must be specified to decrypt %s" % to_native(file_path))



                        data = self._vault.decrypt(data)

                                          

                        real_path = self._create_content_tempfile(data)

                        self._tempfiles.add(real_path)



            return real_path



        except OSError as ex:

            raise AnsibleParserError(f"an error occurred while trying to read the file {to_text(real_path)!r}.") from ex



    def cleanup_tmp_file(self, file_path: str) -> None:

        

        if file_path in self._tempfiles:

            os.unlink(file_path)

            self._tempfiles.remove(file_path)



    def cleanup_all_tmp_files(self) -> None:

        

        for f in list(self._tempfiles):

            try:

                self.cleanup_tmp_file(f)

            except Exception as e:

                display.warning("Unable to cleanup temp files: %s" % to_text(e))



    def find_vars_files(self, path: str, name: str, extensions: list[str] | None = None, allow_dir: bool = True) -> list[str]:

        



        b_path = to_bytes(os.path.join(path, name))

        found = []



        if extensions is None:

                                                                           

            extensions = [''] + C.YAML_FILENAME_EXTENSIONS

                                      

        for ext in extensions:



            if '.' in ext:

                full_path = b_path + to_bytes(ext)

            elif ext:

                full_path = b'.'.join([b_path, to_bytes(ext)])

            else:

                full_path = b_path



            if self.path_exists(full_path):

                if self.is_directory(full_path):

                    if allow_dir:

                        found.extend(self._get_dir_vars_files(to_text(full_path), extensions))

                    else:

                        continue

                else:

                    found.append(to_text(full_path))

                break

        return found



    def _get_dir_vars_files(self, path: str, extensions: list[str]) -> list[str]:

        found = []

        for spath in sorted(self.list_directory(path)):

            if not spath.startswith(u'.') and not spath.endswith(u'~'):                           



                ext = os.path.splitext(spath)[-1]

                full_spath = os.path.join(path, spath)



                if self.is_directory(full_spath) and not ext:                           

                    found.extend(self._get_dir_vars_files(full_spath, extensions))

                elif self.is_file(full_spath) and (not ext or to_text(ext) in extensions):

                                                                               

                    found.append(full_spath)



        return found

