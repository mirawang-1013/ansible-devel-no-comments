                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from abc import abstractmethod



from ansible.errors import AnsibleFileNotFound

from ansible.plugins import AnsiblePlugin

from ansible.utils.display import Display



import typing as t



if t.TYPE_CHECKING:

    from ansible.parsing import dataloader as _dataloader

    from ansible import template as _template



display = Display()



__all__ = ['LookupBase']





class LookupBase(AnsiblePlugin):

    accept_args_markers: t.ClassVar[bool] = False

    """
    When `False`, plugin invocation is skipped when a top-level argument is a `Marker`, with the first such value substituted as the plugin result.
    This ensures that only plugins which understand `Marker` instances for top-level arguments will encounter them.
    """



    accept_lazy_markers: t.ClassVar[bool] = False

    """
    When `False`, plugins will trigger a `MarkerError` exception when attempting to retrieve a `Marker` from a lazy container.
    This ensures that only plugins which understand lazy retrieval of `Marker` instances will encounter them.
    """



    def __init__(self, loader: _dataloader.DataLoader | None = None, templar: _template.Templar | None = None, **kwargs) -> None:



        super(LookupBase, self).__init__()



        self._loader = loader

        self._templar = templar



                                                                                                           

        self._display = display



    def get_basedir(self, variables):

        if 'role_path' in variables:

            return variables['role_path']

        else:

            return self._loader.get_basedir()



    @staticmethod

    def _flatten(terms):

        ret = []

        for term in terms:

            if isinstance(term, (list, tuple)):

                ret.extend(term)

            else:

                ret.append(term)

        return ret



    @staticmethod

    def _combine(a, b):

        results = []

        for x in a:

            for y in b:

                results.append(LookupBase._flatten([x, y]))

        return results



    @staticmethod

    def _flatten_hash_to_list(terms):

        ret = []

        for key in terms:

            ret.append({'key': key, 'value': terms[key]})

        return ret



    @abstractmethod

    def run(self, terms, variables, **kwargs):

        

        pass



    def find_file_in_search_path(self, myvars, subdir, needle, ignore_missing=False):

        



        if 'ansible_search_path' in myvars:

            paths = myvars['ansible_search_path']

        else:

            paths = [self.get_basedir(myvars)]



        result = None

        try:

            result = self._loader.path_dwim_relative_stack(paths, subdir, needle, is_role=bool('role_path' in myvars))

        except AnsibleFileNotFound:

            if not ignore_missing:

                self._display.warning("Unable to find '%s' in expected paths (use -vvvvv to see paths)" % needle)



        return result



    def _deprecate_inline_kv(self):

                                                                                               

                                                                                                                                                           

        pass

