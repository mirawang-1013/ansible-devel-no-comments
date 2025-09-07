



from __future__ import annotations





def main():

    

    import os

    import sys

    import types



                                                                                                           

    vendor_module_name = 'ansible._vendor'



    vendor_module = types.ModuleType(vendor_module_name)

    vendor_module.__file__ = os.path.join(os.path.sep.join(os.path.abspath(__file__).split(os.path.sep)[:-8]), 'lib/ansible/_vendor/__init__.py')

    vendor_module.__path__ = []

    vendor_module.__package__ = vendor_module_name



    sys.modules[vendor_module_name] = vendor_module



    import ansible

    import contextlib

    import datetime

    import json

    import re

    import runpy

    import subprocess

    import traceback

    import warnings



    ansible_path = os.path.dirname(os.path.dirname(ansible.__file__))

    temp_path = os.environ['SANITY_TEMP_PATH'] + os.path.sep

    external_python = os.environ.get('SANITY_EXTERNAL_PYTHON')

    yaml_to_json_path = os.environ.get('SANITY_YAML_TO_JSON')

    collection_full_name = os.environ.get('SANITY_COLLECTION_FULL_NAME')

    collection_root = os.environ.get('ANSIBLE_COLLECTIONS_PATH')

    import_type = os.environ.get('SANITY_IMPORTER_TYPE')



    try:

                                      

        from importlib import import_module

    except ImportError:



        def import_module(name, package=None):                                               

            assert package is None

            __import__(name)

            return sys.modules[name]



    from io import BytesIO, TextIOWrapper



    try:

        from importlib.util import spec_from_loader, module_from_spec

        from importlib.machinery import SourceFileLoader, ModuleSpec                                 

    except ImportError:

        has_py3_loader = False

    else:

        has_py3_loader = True



    if collection_full_name:

                                                                         



                                        

        from ansible.utils.collection_loader._collection_finder import _AnsibleCollectionFinder

        from ansible.utils.collection_loader import _collection_finder, _to_text



        yaml_to_dict_cache = {}



                                                                            

        iso_date_marker = 'isodate:f23983df-f3df-453c-9904-bcd08af468cc:'

        iso_date_re = re.compile('^%s([0-9]{4})-([0-9]{2})-([0-9]{2})$' % iso_date_marker)



        def parse_value(value):

            

            if isinstance(value, str):

                match = iso_date_re.search(value)



                if match:

                    value = datetime.date(int(match.group(1)), int(match.group(2)), int(match.group(3)))



            return value



        def object_hook(data):

            

            return dict((key, parse_value(value)) for key, value in data.items())



        def yaml_to_dict(yaml: str | bytes, content_id):

            

            if content_id in yaml_to_dict_cache:

                return yaml_to_dict_cache[content_id]



            try:

                cmd = [external_python, yaml_to_json_path]

                proc = subprocess.Popen(cmd,                                       

                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

                stdout, stderr = proc.communicate(_to_text(yaml))



                if proc.returncode != 0:

                    raise Exception('command %s failed with return code %d: %s' % (cmd, proc.returncode, stderr))



                data = yaml_to_dict_cache[content_id] = json.loads(stdout, object_hook=object_hook)



                return data

            except Exception as ex:

                raise Exception(f'internal importer error - failed to parse yaml: {ex}')



        _collection_finder._meta_yml_to_dict = yaml_to_dict                                    



        collection_loader = _AnsibleCollectionFinder(paths=[collection_root])

                                        

        collection_loader._install()                                    

    else:

                                                                         

        collection_loader = None



    if collection_loader and import_type == 'plugin':

                                                                             

                                                                                         

        pass

    else:

                                                                                          

        list(map(sys.modules.pop, [m for m in sys.modules if m.partition('.')[0] == ansible.__name__ and m != vendor_module_name]))



    if import_type == 'module':

                                                                                                

                                                                                         

                                                                                        

        ansible_module = types.ModuleType(ansible.__name__)

        ansible_module.__file__ = ansible.__file__

        ansible_module.__path__ = ansible.__path__

        ansible_module.__package__ = ansible.__package__



        sys.modules[ansible.__name__] = ansible_module



    class ImporterAnsibleModuleException(Exception):

        



    class ImporterAnsibleModule:

        



        def __init__(self, *args, **kwargs):

            raise ImporterAnsibleModuleException()



    class RestrictedModuleLoader:

        



        def __init__(self, path, name, restrict_to_module_paths):

            self.path = path

            self.name = name

            self.loaded_modules = set()

            self.restrict_to_module_paths = restrict_to_module_paths



        def find_spec(self, fullname, path=None, target=None):                                   

                                                                                                                         

            

            loader = self._get_loader(fullname, path=path)

            if loader is not None:

                if has_py3_loader:

                                                                                                                                                    

                    return spec_from_loader(fullname, loader)                          

                raise ImportError("Failed to import '%s' due to a bug in ansible-test. Check importlib imports for typos." % fullname)

            return None



        def find_module(self, fullname, path=None):

                                                                                             

            

            return self._get_loader(fullname, path=path)



        def _get_loader(self, fullname, path=None):

                                                                                             

            

            if fullname in self.loaded_modules:

                return None                                                



            if is_name_in_namepace(fullname, ['ansible']):

                if not self.restrict_to_module_paths:

                    return None                                                                   



                if fullname in ('ansible.module_utils.basic',):

                    return self                                                 



                if is_name_in_namepace(fullname, ['ansible.module_utils', self.name]):

                    return None                                                         



                if any(os.path.exists(candidate_path) for candidate_path in convert_ansible_name_to_absolute_paths(fullname)):

                    return self                                               



                return None                                                       



            if is_name_in_namepace(fullname, ['ansible_collections']):

                if not collection_loader:

                    return self                                                                       



                if not self.restrict_to_module_paths:

                    return None                                                                   



                if is_name_in_namepace(fullname, ['ansible_collections...plugins.module_utils', self.name]):

                    return None                                                         



                if collection_loader.find_module(fullname, path):

                    return self                                                  



                return None                                                          



                                           

            return None



        def create_module(self, spec):                                   

                                                                

            

            return None



        def exec_module(self, module):

                                                                                    

            

            fullname = module.__spec__.name

            if fullname == 'ansible.module_utils.basic':

                self.loaded_modules.add(fullname)

                for path in convert_ansible_name_to_absolute_paths(fullname):

                    if not os.path.exists(path):

                        continue

                    loader = SourceFileLoader(fullname, path)

                    spec = spec_from_loader(fullname, loader)

                    real_module = module_from_spec(spec)

                    loader.exec_module(real_module)

                    real_module.AnsibleModule = ImporterAnsibleModule                              

                    real_module._load_params = lambda *args, **kwargs: {}                                                                 

                    sys.modules[fullname] = real_module

                    return None

                raise ImportError('could not find "%s"' % fullname)

            raise ImportError('import of "%s" is not allowed in this context' % fullname)



        def load_module(self, fullname):

                                                                                   

            

            if fullname == 'ansible.module_utils.basic':

                module = self.__load_module(fullname)



                                                                                  

                module.AnsibleModule = ImporterAnsibleModule                              

                                                                                                  

                module._load_params = lambda *args, **kwargs: {}                                                                 



                return module



            raise ImportError('import of "%s" is not allowed in this context' % fullname)



        def __load_module(self, fullname):

                                                                     

            

            self.loaded_modules.add(fullname)

            return import_module(fullname)



    def run(restrict_to_module_paths):

        

        base_dir = os.getcwd()

        messages = set()



        for path in sys.argv[1:] or sys.stdin.read().splitlines():

            name = convert_relative_path_to_name(path)

            test_python_module(path, name, base_dir, messages, restrict_to_module_paths)



        if messages:

            sys.exit(10)



    def test_python_module(path, name, base_dir, messages, restrict_to_module_paths):

        

        if name in sys.modules:

            return                                                       



        is_ansible_module = (path.startswith('lib/ansible/modules/') or path.startswith('plugins/modules/')) and os.path.basename(path) != '__init__.py'

        run_main = is_ansible_module



        if path == 'lib/ansible/modules/async_wrapper.py':

                                                                                                                             

            run_main = False



        capture_normal = Capture()

        capture_main = Capture()



        run_module_ok = False



        try:

            with monitor_sys_modules(path, messages):

                with restrict_imports(path, name, messages, restrict_to_module_paths):

                    with capture_output(capture_normal):

                        import_module(name)



            if run_main:

                run_module_ok = is_ansible_module



                with monitor_sys_modules(path, messages):

                    with restrict_imports(path, name, messages, restrict_to_module_paths):

                        with capture_output(capture_main):

                            runpy.run_module(name, run_name='__main__', alter_sys=True)

        except ImporterAnsibleModuleException:

                                                                            

            if not run_module_ok:

                if is_ansible_module:

                    report_message(path, 0, 0, 'module-guard', "AnsibleModule instantiation not guarded by `if __name__ == '__main__'`", messages)

                else:

                    report_message(path, 0, 0, 'non-module', "AnsibleModule instantiated by import of non-module", messages)

        except BaseException as ex:                                                  

                                                                             

            exc_type, _exc, exc_tb = sys.exc_info()

            message = str(ex)

            results = list(reversed(traceback.extract_tb(exc_tb)))

            line = 0

            offset = 0

            full_path = os.path.join(base_dir, path)

            base_path = base_dir + os.path.sep

            source = None



                                          

            message = re.sub(r'\n *', ': ', message)



            for result in results:

                if result[0] == full_path:

                                                                  

                    line = result[1] or 0



                if not source and result[0].startswith(base_path) and not result[0].startswith(temp_path):

                                                                                                      

                    source = (os.path.relpath(result[0], base_path), result[1] or 0, 0)



            if isinstance(ex, SyntaxError):

                                                                       

                if ex.filename == full_path:                                               

                                                                      

                    line = ex.lineno or 0                                               

                    offset = ex.offset or 0                                               

                elif ex.filename.startswith(base_path) and not ex.filename.startswith(temp_path):                                               

                                                                  

                    source = (os.path.relpath(ex.filename, base_path), ex.lineno or 0, ex.offset or 0)                                               



                                                                      

                                                                                      

                message = re.sub(r' \(.*?, line [0-9]+\)$', '', message)



            if source and source[0] != path:

                message += ' (at %s:%d:%d)' % (source[0], source[1], source[2])



            report_message(path, line, offset, 'traceback', '%s: %s' % (exc_type.__name__, message), messages)

        finally:

            capture_report(path, capture_normal, messages)

            capture_report(path, capture_main, messages)



    def is_name_in_namepace(name, namespaces):

        

        name_parts = name.split('.')



        for namespace in namespaces:

            namespace_parts = namespace.split('.')

            length = min(len(name_parts), len(namespace_parts))



            truncated_name = name_parts[0:length]

            truncated_namespace = namespace_parts[0:length]



                                                                   

                                                                                                                         

            for idx, part in enumerate(truncated_namespace):

                if not part:

                    truncated_name[idx] = part



                                                                      

                                                                                               

            if truncated_name == truncated_namespace:

                return True



        return False



    def check_sys_modules(path, before, messages):

        

        after = sys.modules

        removed = set(before.keys()) - set(after.keys())

        changed = set(key for key, value in before.items() if key in after and value != after[key])



                                                                                                       



        for module in sorted(removed):

            report_message(path, 0, 0, 'unload', 'unloading of "%s" in sys.modules is not supported' % module, messages)



        for module in sorted(changed):

            report_message(path, 0, 0, 'reload', 'reloading of "%s" in sys.modules is not supported' % module, messages)



    def convert_ansible_name_to_absolute_paths(name):

        

        return [

            os.path.join(ansible_path, name.replace('.', os.path.sep)),

            os.path.join(ansible_path, name.replace('.', os.path.sep)) + '.py',

        ]



    def convert_relative_path_to_name(path):

        

        if path.endswith('/__init__.py'):

            clean_path = os.path.dirname(path)

        else:

            clean_path = path



        clean_path = os.path.splitext(clean_path)[0]



        name = clean_path.replace(os.path.sep, '.')



        if collection_loader:

                                                                                                                       

            name = 'ansible_collections.%s.%s' % (collection_full_name, name)

        else:

                                                                                          

            name = name[len('lib/'):]



        return name



    class Capture:

        



        def __init__(self):

                                                                                                               

            self.stdout = TextIOWrapper(BytesIO())

            self.stderr = TextIOWrapper(BytesIO())



    def capture_report(path, capture, messages):

        

                                                                       

        capture.stdout.flush()

        capture.stderr.flush()

        stdout_value = capture.stdout.buffer.getvalue()

        if stdout_value:

            first = stdout_value.decode().strip().splitlines()[0].strip()

            report_message(path, 0, 0, 'stdout', first, messages)



        stderr_value = capture.stderr.buffer.getvalue()

        if stderr_value:

            first = stderr_value.decode().strip().splitlines()[0].strip()

            report_message(path, 0, 0, 'stderr', first, messages)



    def report_message(path, line, column, code, message, messages):

        

        message = '%s:%d:%d: %s: %s' % (path, line, column, code, message)



        if message not in messages:

            messages.add(message)

            print(message)



    @contextlib.contextmanager

    def restrict_imports(path, name, messages, restrict_to_module_paths):

        

        restricted_loader = RestrictedModuleLoader(path, name, restrict_to_module_paths)



                                    

        sys.meta_path.insert(0, restricted_loader)

        sys.path_importer_cache.clear()



        try:

            yield

        finally:

            if import_type == 'plugin' and not collection_loader:

                from ansible.utils.collection_loader._collection_finder import _AnsibleCollectionFinder



                _AnsibleCollectionFinder._remove()                                    



            if sys.meta_path[0] != restricted_loader:

                report_message(path, 0, 0, 'metapath', 'changes to sys.meta_path[0] are not permitted', messages)



            while restricted_loader in sys.meta_path:

                                            

                sys.meta_path.remove(restricted_loader)



            sys.path_importer_cache.clear()



    @contextlib.contextmanager

    def monitor_sys_modules(path, messages):

        

        snapshot = sys.modules.copy()



        try:

            yield

        finally:

            check_sys_modules(path, snapshot, messages)



            for key in set(sys.modules.keys()) - set(snapshot.keys()):

                if is_name_in_namepace(key, ('ansible', 'ansible_collections')):

                    del sys.modules[key]                                                             



    @contextlib.contextmanager

    def capture_output(capture):

        

        old_stdout = sys.stdout

        old_stderr = sys.stderr



        sys.stdout = capture.stdout

        sys.stderr = capture.stderr



                                                                      

        for module in sys.modules.values():

            try:

                                                     

                module.__warningregistry__.clear()

            except AttributeError:

                pass



        with warnings.catch_warnings():

            warnings.simplefilter('error')



            if collection_loader and import_type == 'plugin':

                warnings.filterwarnings(

                    "ignore",

                    "AnsibleCollectionFinder has already been configured")



            try:

                yield

            finally:

                sys.stdout = old_stdout

                sys.stderr = old_stderr



    run(import_type == 'module')





if __name__ == '__main__':

    main()

