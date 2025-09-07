



from __future__ import annotations



import os

import typing as t



import astroid



from pylint.checkers import BaseChecker



ANSIBLE_TEST_MODULES_PATH = os.environ['ANSIBLE_TEST_MODULES_PATH']

ANSIBLE_TEST_MODULE_UTILS_PATH = os.environ['ANSIBLE_TEST_MODULE_UTILS_PATH']





class UnwantedEntry:

    

    def __init__(

            self,

            alternative,             

            modules_only=False,              

            names=None,                                       

            ignore_paths=None,                                       

            ansible_test_only=False,              

    ):                       

        self.alternative = alternative

        self.modules_only = modules_only

        self.names = set(names) if names else set()

        self.ignore_paths = ignore_paths

        self.ansible_test_only = ansible_test_only



    def applies_to(self, path, name=None):                                        

        

        if self.names:

            if not name:

                return False



            if name not in self.names:

                return False



        if self.ignore_paths and any(path.endswith(ignore_path) for ignore_path in self.ignore_paths):

            return False



        if self.ansible_test_only and '/test/lib/ansible_test/_internal/' not in path:

            return False



        if self.modules_only:

            return is_module_path(path)



        return True





def is_module_path(path):                       

    

    return path.startswith(ANSIBLE_TEST_MODULES_PATH) or path.startswith(ANSIBLE_TEST_MODULE_UTILS_PATH)





class AnsibleUnwantedChecker(BaseChecker):

    



    name = 'unwanted'



    BAD_IMPORT = 'ansible-bad-import'

    BAD_IMPORT_FROM = 'ansible-bad-import-from'

    BAD_FUNCTION = 'ansible-bad-function'

    BAD_MODULE_IMPORT = 'ansible-bad-module-import'



    msgs = dict(

        E5101=('Import %s instead of %s',

               BAD_IMPORT,

               'Identifies imports which should not be used.'),

        E5102=('Import %s from %s instead of %s',

               BAD_IMPORT_FROM,

               'Identifies imports which should not be used.'),

        E5103=('Call %s instead of %s',

               BAD_FUNCTION,

               'Identifies functions which should not be used.'),

        E5104=('Import external package or ansible.module_utils not %s',

               BAD_MODULE_IMPORT,

               'Identifies imports which should not be used.'),

    )



    unwanted_imports = {

                                                            

        'urllib2': UnwantedEntry(

            'ansible.module_utils.urls',

            ignore_paths=(

                '/lib/ansible/module_utils/urls.py',

            )

        ),



                                                                    

        'collections': UnwantedEntry(

            'collections.abc',

            names=(

                'MappingView',

                'ItemsView',

                'KeysView',

                'ValuesView',

                'Mapping', 'MutableMapping',

                'Sequence', 'MutableSequence',

                'Set', 'MutableSet',

                'Container',

                'Hashable',

                'Sized',

                'Callable',

                'Iterable',

                'Iterator',

            )

        ),



        'ansible.module_utils.six': UnwantedEntry(

            'the Python standard library equivalent'

        ),

    }



    unwanted_functions = {

                                                                             

        'tempfile.mktemp': UnwantedEntry('tempfile.mkstemp'),



                                          

        'posix.chmod': UnwantedEntry('verified_chmod',

                                     ansible_test_only=True),



        'sys.exit': UnwantedEntry('exit_json or fail_json',

                                  ignore_paths=(

                                      '/lib/ansible/module_utils/basic.py',

                                      '/lib/ansible/modules/async_wrapper.py',

                                  ),

                                  modules_only=True),



        'builtins.print': UnwantedEntry('module.log or module.debug',

                                        ignore_paths=(

                                            '/lib/ansible/module_utils/basic.py',

                                        ),

                                        modules_only=True),

    }



    def visit_import(self, node):                                               

        

        for name in node.names:

            self._check_import(node, name[0])



    def visit_importfrom(self, node):                                                   

        

        self._check_importfrom(node, node.modname, node.names)



    def visit_attribute(self, node):                                                  

        

        last_child = node.last_child()



                                                                                       

        if not isinstance(last_child, astroid.node_classes.Name):

            return



        module = last_child.name



        entry = self.unwanted_imports.get(module)



        if entry and entry.names:

            if entry.applies_to(self.linter.current_file, node.attrname):

                self.add_message(self.BAD_IMPORT_FROM, args=(node.attrname, entry.alternative, module), node=node)



    def visit_call(self, node):                                             

        

        try:

            for i in node.func.inferred():

                func = None



                if isinstance(i, astroid.scoped_nodes.FunctionDef) and isinstance(i.parent, astroid.scoped_nodes.Module):

                    func = '%s.%s' % (i.parent.name, i.name)



                if not func:

                    continue



                entry = self.unwanted_functions.get(func)



                if entry and entry.applies_to(self.linter.current_file):

                    self.add_message(self.BAD_FUNCTION, args=(entry.alternative, func), node=node)

        except astroid.exceptions.InferenceError:

            pass



    def _check_import(self, node, modname):                                                    

        

        self._check_module_import(node, modname)



        entry = self.unwanted_imports.get(modname)



        if not entry:

            return



        if entry.applies_to(self.linter.current_file):

            self.add_message(self.BAD_IMPORT, args=(entry.alternative, modname), node=node)



    def _check_importfrom(self, node, modname, names):                                                                     

        

        self._check_module_import(node, modname)



        entry = self.unwanted_imports.get(modname)



        if not entry:

            return



        for name in names:

            if entry.applies_to(self.linter.current_file, name[0]):

                self.add_message(self.BAD_IMPORT_FROM, args=(name[0], entry.alternative, modname), node=node)



    def _check_module_import(self, node, modname):                                                                                              

        

        if not is_module_path(self.linter.current_file):

            return



        if modname == 'ansible.module_utils' or modname.startswith('ansible.module_utils.'):

            return



        if modname == 'ansible' or modname.startswith('ansible.'):

            self.add_message(self.BAD_MODULE_IMPORT, args=(modname,), node=node)





def register(linter):

    

    linter.register_checker(AnsibleUnwantedChecker(linter))

