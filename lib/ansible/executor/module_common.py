                                                          

                                                  

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import ast

import base64

import dataclasses

import datetime

import json

import os

import pathlib

import pickle

import shlex

import zipfile

import re

import pkgutil

import types

import typing as t



from ast import AST, Import, ImportFrom

from io import BytesIO



from ansible._internal import _locking

from ansible._internal._ansiballz import _builder

from ansible._internal import _ansiballz

from ansible._internal._datatag import _utils

from ansible.module_utils._internal import _dataclass_validation

from ansible.module_utils.common.yaml import yaml_load

from ansible.module_utils.datatag import deprecator_from_collection_name

from ansible._internal._datatag._tags import Origin

from ansible.module_utils.common.json import Direction, get_module_encoder

from ansible.release import __version__, __author__

from ansible import constants as C

from ansible.errors import AnsibleError

from ansible.executor.interpreter_discovery import InterpreterDiscoveryRequiredError

from ansible.executor.powershell import module_manifest as ps_manifest

from ansible.module_utils.common.text.converters import to_bytes, to_text, to_native

from ansible.plugins.become import BecomeBase

from ansible.plugins.loader import module_utils_loader

from ansible._internal._templating._engine import TemplateOptions, TemplateEngine

from ansible.template import Templar

from ansible.utils.collection_loader._collection_finder import _get_collection_metadata, _nested_dict_get

from ansible.module_utils._internal import _json

from ansible.module_utils._internal._ansiballz import _loader

from ansible.module_utils import basic as _basic



if t.TYPE_CHECKING:

    from ansible import template as _template

    from ansible.playbook.task import Task



from ansible.utils.display import Display



import importlib.util

import importlib.machinery



display = Display()





@dataclasses.dataclass(frozen=True, order=True)

class _ModuleUtilsProcessEntry:

    

    name_parts: tuple[str, ...]

    is_ambiguous: bool = False

    child_is_redirected: bool = False

    is_optional: bool = False



    @classmethod

    def from_module(cls, module: types.ModuleType, append: str | None = None) -> t.Self:

        name = module.__name__



        if append:

            name += '.' + append



        return cls.from_module_name(name)



    @classmethod

    def from_module_name(cls, module_name: str) -> t.Self:

        return cls(tuple(module_name.split('.')))





REPLACER = b"#<<INCLUDE_ANSIBLE_MODULE_COMMON>>"

REPLACER_VERSION = b"\"<<ANSIBLE_VERSION>>\""

REPLACER_COMPLEX = b"\"<<INCLUDE_ANSIBLE_MODULE_COMPLEX_ARGS>>\""

REPLACER_WINDOWS = b"# POWERSHELL_COMMON"

REPLACER_JSONARGS = b"<<INCLUDE_ANSIBLE_MODULE_JSON_ARGS>>"

REPLACER_SELINUX = b"<<SELINUX_SPECIAL_FILESYSTEMS>>"



                                                            

_MODULE_UTILS_PATH = os.path.join(os.path.dirname(__file__), '..', 'module_utils')

_SHEBANG_PLACEHOLDER = '# shebang placeholder'



                                                                                





def _strip_comments(source: str) -> str:

                                                     

    buf = []

    for line in source.splitlines():

        l = line.strip()

        if (not l or l.startswith('#')) and l != _SHEBANG_PLACEHOLDER:

            line = ''

        buf.append(line)

    return '\n'.join(buf)





def _read_ansiballz_code() -> str:

    code = (pathlib.Path(_ansiballz.__file__).parent / '_wrapper.py').read_text()



    if not C.DEFAULT_KEEP_REMOTE_FILES:

                                                                               

                                                         

                                                                   

        code = _strip_comments(code)



    return code





_ANSIBALLZ_CODE = _read_ansiballz_code()                                                                   





def _get_ansiballz_code(shebang: str) -> str:

    code = _ANSIBALLZ_CODE

    code = code.replace(_SHEBANG_PLACEHOLDER, shebang)



    return code





                                                                                           

                                                                                      

                        

site_packages = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

CORE_LIBRARY_PATH_RE = re.compile(r'%s/(?P<path>ansible/modules/.*)\.(py|ps1)$' % re.escape(site_packages))

COLLECTION_PATH_RE = re.compile(r'/(?P<path>ansible_collections/[^/]+/[^/]+/plugins/modules/.*)\.(py|ps1)$')



                                                                  

                                                                               

                                                                                    

                                     

                                          

                                                        

                                    

                                                  

NEW_STYLE_PYTHON_MODULE_RE = re.compile(

                      

    br'(?:from +\.{2,} *module_utils.* +import |'

                                  

    br'from +ansible_collections\.[^.]+\.[^.]+\.plugins\.module_utils.* +import |'

    br'import +ansible_collections\.[^.]+\.[^.]+\.plugins\.module_utils.*|'

                           

    br'from +ansible\.module_utils.* +import |'

    br'import +ansible\.module_utils\.)'

)





class ModuleDepFinder(ast.NodeVisitor):

                                                                                                                                                               

    def __init__(self, module_fqn, tree, is_pkg_init=False, *args, **kwargs):

        

        super(ModuleDepFinder, self).__init__(*args, **kwargs)

        self._tree = tree                                                           

        self.submodules = set()

        self.optional_imports = set()

        self.module_fqn = module_fqn

        self.is_pkg_init = is_pkg_init



        self._visit_map = {

            Import: self.visit_Import,

            ImportFrom: self.visit_ImportFrom,

        }



        self.visit(tree)



    def generic_visit(self, node):

        

        generic_visit = self.generic_visit

        visit_map = self._visit_map

        for field, value in ast.iter_fields(node):

            if isinstance(value, list):

                for item in value:

                    if isinstance(item, (Import, ImportFrom)):

                        item.parent = node

                        visit_map[item.__class__](item)

                    elif isinstance(item, AST):

                        generic_visit(item)



    visit = generic_visit



    def visit_Import(self, node):

        

        for alias in node.names:

            if (alias.name.startswith('ansible.module_utils.') or

                    alias.name.startswith('ansible_collections.')):

                py_mod = tuple(alias.name.split('.'))

                self.submodules.add(py_mod)

                                                                                                              

                if node.parent != self._tree:

                    self.optional_imports.add(py_mod)

        self.generic_visit(node)



    def visit_ImportFrom(self, node):

        



                                              

                                                    

                                               

                                                                           

        if node.level > 0:

                                                                                                                                             

            level_slice_offset = -node.level + 1 or None if self.is_pkg_init else -node.level

            if self.module_fqn:

                parts = tuple(self.module_fqn.split('.'))

                if node.module:

                                                            

                    node_module = '.'.join(parts[:level_slice_offset] + (node.module,))

                else:

                                                      

                    node_module = '.'.join(parts[:level_slice_offset])

            else:

                                                 

                node_module = node.module

        else:

                                                   

            node_module = node.module



                                                           

                      

        py_mod = None

        if node.names[0].name == '_six':

            self.submodules.add(('_six',))

        elif node_module.startswith('ansible.module_utils'):

                                                                                       

                                                                                      

                                                                                                    

                                                                             

            py_mod = tuple(node_module.split('.'))



        elif node_module.startswith('ansible_collections.'):

            if node_module.endswith('plugins.module_utils') or '.plugins.module_utils.' in node_module:

                                                                                                                      

                                                                                                           

                                                                    

                                                                                                                       

                py_mod = tuple(node_module.split('.'))

            else:

                                                                 

                                                                                   

                pass



        if py_mod:

            for alias in node.names:

                self.submodules.add(py_mod + (alias.name,))

                                                                                                              

                if node.parent != self._tree:

                    self.optional_imports.add(py_mod + (alias.name,))



        self.generic_visit(node)





def _slurp(path):

    if not os.path.exists(path):

        raise AnsibleError("imported module support code does not exist at %s" % os.path.abspath(path))

    with open(path, 'rb') as fd:

        data = fd.read()

    return data





def _get_shebang(interpreter, task_vars, templar: _template.Templar, args=tuple(), remote_is_local=False):

    

                                                                                 



    interpreter_name = os.path.basename(interpreter).strip()



                              

    interpreter_config = u'ansible_%s_interpreter' % interpreter_name

                    

    interpreter_config_key = "INTERPRETER_%s" % interpreter_name.upper()



    interpreter_out = None



                                                    

    if interpreter_name == 'python':

                                                                                        

        if remote_is_local:

            interpreter_out = task_vars['ansible_playbook_python']



                                                                                     

        elif C.config.get_configuration_definition(interpreter_config_key):



            interpreter_from_config = C.config.get_config_value(interpreter_config_key, variables=task_vars)

            interpreter_out = templar._engine.template(_utils.str_problematic_strip(interpreter_from_config),

                                                       options=TemplateOptions(value_for_omit=C.config.get_config_default(interpreter_config_key)))



                                                                                         

            if not interpreter_out or interpreter_out in ['auto', 'auto_legacy', 'auto_silent', 'auto_legacy_silent']:



                discovered_interpreter_config = u'discovered_interpreter_%s' % interpreter_name

                facts_from_task_vars = task_vars.get('ansible_facts', {})



                if discovered_interpreter_config not in facts_from_task_vars:

                                                                                          

                    raise InterpreterDiscoveryRequiredError("interpreter discovery needed", interpreter_name=interpreter_name, discovery_mode=interpreter_out)

                else:

                    interpreter_out = facts_from_task_vars[discovered_interpreter_config]

        else:

            raise InterpreterDiscoveryRequiredError("interpreter discovery required", interpreter_name=interpreter_name, discovery_mode='auto_legacy')



    elif interpreter_config in task_vars:

                                                                       

        interpreter_out = templar._engine.template(_utils.str_problematic_strip(task_vars.get(interpreter_config)),

                                                   options=TemplateOptions(value_for_omit=None))



    if not interpreter_out:

                                                                                               

        interpreter_out = interpreter



                 

    shebang = u'#!{0}'.format(interpreter_out)

    if args:

        shebang = shebang + u' ' + u' '.join(args)



    return shebang, interpreter_out





class ModuleUtilLocatorBase:

    def __init__(self, fq_name_parts, is_ambiguous=False, child_is_redirected=False, is_optional=False):

        self._is_ambiguous = is_ambiguous

                                                                                               

                                                                                                                      

                                                                                           

        self._child_is_redirected = child_is_redirected

        self._is_optional = is_optional

        self.found = False

        self.redirected = False

        self.fq_name_parts = fq_name_parts

        self.source_code = ''

        self.output_path = ''

        self.is_package = False

        self._collection_name = None

                                                                                                      

                                                                        

        if is_ambiguous and len(self._get_module_utils_remainder_parts(fq_name_parts)) > 1:

            self.candidate_names = [fq_name_parts, fq_name_parts[:-1]]

        else:

            self.candidate_names = [fq_name_parts]



    @property

    def candidate_names_joined(self):

        return ['.'.join(n) for n in self.candidate_names]



    def _handle_redirect(self, name_parts):

        module_utils_relative_parts = self._get_module_utils_remainder_parts(name_parts)



                                                                                                          

        if not module_utils_relative_parts:

            return False



        try:

            collection_metadata = _get_collection_metadata(self._collection_name)

        except ValueError as ve:                                                                       

            if self._is_optional:

                return False

            raise AnsibleError('error processing module_util {0} loading redirected collection {1}: {2}'

                               .format('.'.join(name_parts), self._collection_name, to_native(ve)))



        routing_entry = _nested_dict_get(collection_metadata, ['plugin_routing', 'module_utils', '.'.join(module_utils_relative_parts)])

        if not routing_entry:

            return False

                                                



        dep_or_ts = routing_entry.get('tombstone')

        removed = dep_or_ts is not None

        if not removed:

            dep_or_ts = routing_entry.get('deprecation')



        if dep_or_ts:

            removal_date = dep_or_ts.get('removal_date')

            removal_version = dep_or_ts.get('removal_version')

            warning_text = dep_or_ts.get('warning_text')



            msg = 'module_util {0} has been removed'.format('.'.join(name_parts))

            if warning_text:

                msg += ' ({0})'.format(warning_text)

            else:

                msg += '.'



            display.deprecated(                                                                                                        

                msg=msg,

                version=removal_version,

                removed=removed,

                date=removal_date,

                deprecator=deprecator_from_collection_name(self._collection_name),

            )

        if 'redirect' in routing_entry:

            self.redirected = True

            source_pkg = '.'.join(name_parts)

            self.is_package = True                                   

            redirect_target_pkg = routing_entry['redirect']



                                   

            if not redirect_target_pkg.startswith('ansible_collections'):

                split_fqcn = redirect_target_pkg.split('.')

                if len(split_fqcn) < 3:

                    raise Exception('invalid redirect for {0}: {1}'.format(source_pkg, redirect_target_pkg))

                                                

                redirect_target_pkg = 'ansible_collections.{0}.{1}.plugins.module_utils.{2}'.format(

                    split_fqcn[0],      

                    split_fqcn[1],        

                    '.'.join(split_fqcn[2:])                              

                )

            display.vvv('redirecting module_util {0} to {1}'.format(source_pkg, redirect_target_pkg))

            self.source_code = self._generate_redirect_shim_source(source_pkg, redirect_target_pkg)

            return True

        return False



    def _get_module_utils_remainder_parts(self, name_parts):

                                                                                

        return []



    def _get_module_utils_remainder(self, name_parts):

                                                        

        return '.'.join(self._get_module_utils_remainder_parts(name_parts))



    def _find_module(self, name_parts):

        return False



    def _locate(self, redirect_first=True):

        for candidate_name_parts in self.candidate_names:

            if redirect_first and self._handle_redirect(candidate_name_parts):

                break



            if self._find_module(candidate_name_parts):

                break



            if not redirect_first and self._handle_redirect(candidate_name_parts):

                break



        else:                                                                                                

            if self._child_is_redirected:                      

                self.is_package = True

                self.source_code = ''

            else:                   

                return



        if self.is_package:

            path_parts = candidate_name_parts + ('__init__',)

        else:

            path_parts = candidate_name_parts

        self.found = True

        self.output_path = os.path.join(*path_parts) + '.py'

        self.fq_name_parts = candidate_name_parts



    def _generate_redirect_shim_source(self, fq_source_module, fq_target_module):

        return """
import sys
import {1} as mod

sys.modules['{0}'] = mod
""".format(fq_source_module, fq_target_module)



                                  





class LegacyModuleUtilLocator(ModuleUtilLocatorBase):

    def __init__(self, fq_name_parts, is_ambiguous=False, mu_paths=None, child_is_redirected=False):

        super(LegacyModuleUtilLocator, self).__init__(fq_name_parts, is_ambiguous, child_is_redirected)



        if fq_name_parts[0:2] != ('ansible', 'module_utils'):

            raise Exception('this class can only locate from ansible.module_utils, got {0}'.format(fq_name_parts))



        if fq_name_parts[2] == 'six':

                                                                                                                          

                                                                                                         

            fq_name_parts = ('ansible', 'module_utils', 'six')

            self.candidate_names = [fq_name_parts]



        self._mu_paths = mu_paths

        self._collection_name = 'ansible.builtin'                                                                    

        self._locate(redirect_first=False)                                                 



    def _get_module_utils_remainder_parts(self, name_parts):

        return name_parts[2:]                                                



    def _find_module(self, name_parts):

        rel_name_parts = self._get_module_utils_remainder_parts(name_parts)



                                                

        if len(rel_name_parts) == 1:                                                                              

            paths = self._mu_paths

        else:                                                                                                  

            paths = [os.path.join(p, *rel_name_parts[:-1]) for p in

                     self._mu_paths]                                             



                                              

        self._info = info = importlib.machinery.PathFinder.find_spec('.'.join(name_parts), paths)

        if info is not None and info.origin is not None and os.path.splitext(info.origin)[1] in importlib.machinery.SOURCE_SUFFIXES:

            self.is_package = info.origin.endswith('/__init__.py')

            path = info.origin

        else:

            return False

        self.source_code = Origin(path=path).tag(_slurp(path))



        return True





class CollectionModuleUtilLocator(ModuleUtilLocatorBase):

    def __init__(self, fq_name_parts, is_ambiguous=False, child_is_redirected=False, is_optional=False):

        super(CollectionModuleUtilLocator, self).__init__(fq_name_parts, is_ambiguous, child_is_redirected, is_optional)



        if fq_name_parts[0] != 'ansible_collections':

            raise Exception('CollectionModuleUtilLocator can only locate from ansible_collections, got {0}'.format(fq_name_parts))

        elif len(fq_name_parts) >= 6 and fq_name_parts[3:5] != ('plugins', 'module_utils'):

            raise Exception('CollectionModuleUtilLocator can only locate below ansible_collections.(ns).(coll).plugins.module_utils, got {0}'

                            .format(fq_name_parts))



        self._collection_name = '.'.join(fq_name_parts[1:3])



        self._locate()



    def _find_module(self, name_parts):

                                                                                                                                 

                                          

        if len(name_parts) < 6:

            self.source_code = ''

            self.is_package = True

            return True



                                                                                                                     

                                                                                                                 

                                                                                                              



        collection_pkg_name = '.'.join(name_parts[0:3])

        resource_base_path = os.path.join(*name_parts[3:])



        src = None



                                                 

        src_path = to_native(os.path.join(resource_base_path, '__init__.py'))



        try:

            collection_pkg = importlib.import_module(collection_pkg_name)

            pkg_path = os.path.dirname(collection_pkg.__file__)

        except (ImportError, AttributeError):

            pkg_path = None



        try:

            src = pkgutil.get_data(collection_pkg_name, src_path)

        except ImportError:

            pass



                                                                                                                            



        if src is not None:                      

            self.is_package = True

        else:

            src_path = to_native(resource_base_path + '.py')



            try:

                src = pkgutil.get_data(collection_pkg_name, src_path)

            except ImportError:

                pass



        if src is None:                      

            return False



                                                                                                           



        if pkg_path:

            origin = Origin(path=os.path.join(pkg_path, src_path))

        else:

                                                                   

            origin = Origin(description=f'<synthetic collection package for {collection_pkg_name}!r>')



        self.source_code = origin.tag(src)

        return True



    def _get_module_utils_remainder_parts(self, name_parts):

        return name_parts[5:]                                                                            





def _make_zinfo(filename: str, date_time: datetime.datetime, zf: zipfile.ZipFile | None = None) -> zipfile.ZipInfo:

    zinfo = zipfile.ZipInfo(

        filename=filename,

        date_time=date_time.utctimetuple()[:6],

    )



    if zf:

        zinfo.compress_type = zf.compression



    return zinfo





@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)

class ModuleMetadata:

    @classmethod

    def __post_init__(cls):

        _dataclass_validation.inject_post_init_validation(cls)





@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)

class ModuleMetadataV1(ModuleMetadata):

    serialization_profile: str





metadata_versions: dict[t.Any, type[ModuleMetadata]] = {

    1: ModuleMetadataV1,

}



_DEFAULT_LEGACY_METADATA = ModuleMetadataV1(serialization_profile='legacy')





def _get_module_metadata(module: ast.Module) -> ModuleMetadata:

                                                  

    if not C.config.get_config_value('_MODULE_METADATA'):

        return _DEFAULT_LEGACY_METADATA



    metadata_nodes: list[ast.Assign] = []



    for node in module.body:

        if isinstance(node, ast.Assign):

            if len(node.targets) == 1:

                target = node.targets[0]



                if isinstance(target, ast.Name):

                    if target.id == 'METADATA':

                        metadata_nodes.append(node)



    if not metadata_nodes:

        return _DEFAULT_LEGACY_METADATA



    if len(metadata_nodes) > 1:

        raise ValueError('Module METADATA must defined only once.')



    metadata_node = metadata_nodes[0]



    if not isinstance(metadata_node.value, ast.Constant):

        raise TypeError(f'Module METADATA node must be {ast.Constant} not {type(metadata_node)}.')



    unparsed_metadata = metadata_node.value.value



    if not isinstance(unparsed_metadata, str):

        raise TypeError(f'Module METADATA must be {str} not {type(unparsed_metadata)}.')



    try:

        parsed_metadata = yaml_load(unparsed_metadata)

    except Exception as ex:

        raise ValueError('Module METADATA must be valid YAML.') from ex



    if not isinstance(parsed_metadata, dict):

        raise TypeError(f'Module METADATA must parse to {dict} not {type(parsed_metadata)}.')



    schema_version = parsed_metadata.pop('schema_version', None)



    if not (metadata_type := metadata_versions.get(schema_version)):

        raise ValueError(f'Module METADATA schema_version {schema_version} is unknown.')



    try:

        metadata = metadata_type(**parsed_metadata)                

    except Exception as ex:

        raise ValueError('Module METADATA is invalid.') from ex



    return metadata





def recursive_finder(

    name: str,

    module_fqn: str,

    module_data: str | bytes,

    zf: zipfile.ZipFile,

    date_time: datetime.datetime,

    extension_manager: _builder.ExtensionManager,

) -> ModuleMetadata:

    

                                                                                   

                                     

                                                                           

                                                                                   

                                                             

                                                                                                                       

    py_module_cache = {

        ('ansible',): (

            b'from pkgutil import extend_path\n'

            b'__path__=extend_path(__path__,__name__)\n'

            b'__version__="' + to_bytes(__version__) +

            b'"\n__author__="' + to_bytes(__author__) + b'"\n',

            'ansible/__init__.py'),

        ('ansible', 'module_utils'): (

            b'from pkgutil import extend_path\n'

            b'__path__=extend_path(__path__,__name__)\n',

            'ansible/module_utils/__init__.py')}



    module_utils_paths = [p for p in module_utils_loader._get_paths(subdirs=False) if os.path.isdir(p)]

    module_utils_paths.append(_MODULE_UTILS_PATH)



    tree = _compile_module_ast(name, module_data)

    module_metadata = _get_module_metadata(tree)

    finder = ModuleDepFinder(module_fqn, tree)



    if not isinstance(module_metadata, ModuleMetadataV1):

        raise NotImplementedError()



    profile = module_metadata.serialization_profile



                                                                                                               

                                                                                                    

    modules_to_process = [_ModuleUtilsProcessEntry(m, True, False, is_optional=m in finder.optional_imports) for m in finder.submodules]



                                                   

    modules_to_process.extend((

        _ModuleUtilsProcessEntry.from_module(_loader),

        _ModuleUtilsProcessEntry.from_module(_basic),

        _ModuleUtilsProcessEntry.from_module_name(_json.get_module_serialization_profile_module_name(profile, True)),

        _ModuleUtilsProcessEntry.from_module_name(_json.get_module_serialization_profile_module_name(profile, False)),

    ))



    modules_to_process.extend(_ModuleUtilsProcessEntry.from_module_name(name) for name in extension_manager.module_names)



    module_info: ModuleUtilLocatorBase



                                                                                                             

    while modules_to_process:

        modules_to_process.sort()                                                                                          

        entry = modules_to_process.pop(0)



        if entry.name_parts in py_module_cache:

                                                                                                                      

            continue



        if entry.name_parts[0:2] == ('ansible', 'module_utils'):

            module_info = LegacyModuleUtilLocator(entry.name_parts, is_ambiguous=entry.is_ambiguous,

                                                  mu_paths=module_utils_paths, child_is_redirected=entry.child_is_redirected)

        elif entry.name_parts[0] == 'ansible_collections':

            module_info = CollectionModuleUtilLocator(entry.name_parts, is_ambiguous=entry.is_ambiguous,

                                                      child_is_redirected=entry.child_is_redirected, is_optional=entry.is_optional)

        else:

                                      

            display.warning('ModuleDepFinder improperly found a non-module_utils import %s'

                            % [entry.name_parts])

            continue



                                                                        

        if not module_info.found:

            if entry.is_optional:

                                                                                                      

                continue

                                                   

            msg = 'Could not find imported module support code for {0}. Looked for ({1})'.format(module_fqn, module_info.candidate_names_joined)

            raise AnsibleError(msg)



                                                                                                                           

                                     

        if module_info.fq_name_parts in py_module_cache:

            continue



        tree = _compile_module_ast('.'.join(module_info.fq_name_parts), module_info.source_code)

        finder = ModuleDepFinder('.'.join(module_info.fq_name_parts), tree, module_info.is_package)

        modules_to_process.extend(_ModuleUtilsProcessEntry(m, True, False, is_optional=m in finder.optional_imports)

                                  for m in finder.submodules if m not in py_module_cache)



                                                              

        py_module_cache[module_info.fq_name_parts] = (module_info.source_code, module_info.output_path)



                                                      

        accumulated_pkg_name = []

        for pkg in module_info.fq_name_parts[:-1]:

            accumulated_pkg_name.append(pkg)                                             

            normalized_name = tuple(accumulated_pkg_name)                                                           

            if normalized_name not in py_module_cache:

                modules_to_process.append(_ModuleUtilsProcessEntry(normalized_name, False, module_info.redirected, is_optional=entry.is_optional))



    for py_module_name in py_module_cache:

        source_code, py_module_file_name = py_module_cache[py_module_name]



        zf.writestr(_make_zinfo(py_module_file_name, date_time, zf=zf), source_code)



        if extension_manager.debugger_enabled and (origin := Origin.get_tag(source_code)) and origin.path:

            extension_manager.source_mapping[origin.path] = py_module_file_name



        mu_file = to_text(py_module_file_name, errors='surrogate_or_strict')

        display.vvvvv("Including module_utils file %s" % mu_file)



    return module_metadata





def _compile_module_ast(module_name: str, source_code: str | bytes) -> ast.Module:

    origin = Origin.get_tag(source_code) or Origin.UNKNOWN



                                                               

    try:

        tree = t.cast(ast.Module, compile(source_code, str(origin), 'exec', ast.PyCF_ONLY_AST))

    except SyntaxError as ex:

        raise AnsibleError(f"Unable to compile {module_name!r}.", obj=origin.replace(line_num=ex.lineno, col_num=ex.offset)) from ex



    return tree





def _is_binary(b_module_data):

    

    textchars = bytearray(set([7, 8, 9, 10, 12, 13, 27]) | set(range(0x20, 0x100)) - set([0x7f]))

    start = b_module_data[:1024]

    return bool(start.translate(None, textchars))





def _get_ansible_module_fqn(module_path):

    

    remote_module_fqn = None



                            

    match = CORE_LIBRARY_PATH_RE.search(module_path)

    if not match:

                                           

        match = COLLECTION_PATH_RE.search(module_path)



                                                                 

    if match:

        path = match.group('path')

        if '.' in path:

                                                                                      

                                                 

            raise ValueError('Module name (or path) was not a valid python identifier')



        remote_module_fqn = '.'.join(path.split('/'))

    else:

                                                                                           

        raise ValueError("Unable to determine module's fully qualified name")



    return remote_module_fqn





def _add_module_to_zip(

    zf: zipfile.ZipFile,

    date_time: datetime.datetime,

    remote_module_fqn: str,

    b_module_data: bytes,

    module_path: str,

    extension_manager: _builder.ExtensionManager,

) -> None:

    

    module_path_parts = remote_module_fqn.split('.')



                      

    zip_module_path = '/'.join(module_path_parts) + '.py'

    zf.writestr(

        _make_zinfo(zip_module_path, date_time, zf=zf),

        b_module_data

    )



    if extension_manager.debugger_enabled:

        extension_manager.source_mapping[module_path] = zip_module_path



    existing_paths: frozenset[str]



                                                    

    if module_path_parts[0] == 'ansible':

                                                                             

        start = 2

        existing_paths = frozenset()

    else:

                                                                 

        start = 1

        existing_paths = frozenset(zf.namelist())



    for idx in range(start, len(module_path_parts)):

        package_path = '/'.join(module_path_parts[:idx]) + '/__init__.py'

                                                                                                                                          

        if package_path in existing_paths:

            continue

                                                                                               

                                                                

        zf.writestr(

            _make_zinfo(package_path, date_time, zf=zf),

            b''

        )





@dataclasses.dataclass(kw_only=True, slots=True, frozen=True)

class _BuiltModule:

    

    b_module_data: bytes

    module_style: t.Literal['binary', 'new', 'non_native_want_json', 'old']

    shebang: str | None

    serialization_profile: str





@dataclasses.dataclass(kw_only=True, slots=True, frozen=True)

class _CachedModule:

    



                                                                                                                                            



    zip_data: bytes

    metadata: ModuleMetadata

    source_mapping: dict[str, str]

    """A mapping of controller absolute source locations to target relative source locations within the AnsiballZ payload."""



    def dump(self, path: str) -> None:

        temp_path = pathlib.Path(path + '-part')



        with temp_path.open('wb') as cache_file:

            pickle.dump(self, cache_file)



        temp_path.rename(path)



    @classmethod

    def load(cls, path: str) -> t.Self:

        with pathlib.Path(path).open('rb') as cache_file:

            return pickle.load(cache_file)





def _find_module_utils(

        *,

        module_name: str,

        b_module_data: bytes,

        module_path: str,

        module_args: dict[object, object],

        task_vars: dict[str, object],

        templar: Templar,

        module_compression: str,

        async_timeout: int,

        become_plugin: BecomeBase | None,

        environment: dict[str, str],

        remote_is_local: bool = False

) -> _BuiltModule:

    

    module_substyle: t.Literal['binary', 'jsonargs', 'non_native_want_json', 'old', 'powershell', 'python']

    module_style: t.Literal['binary', 'new', 'non_native_want_json', 'old']

    module_substyle = module_style = 'old'



                                                                           

                                                                      

                                                               

                                                                              

                                                                           

                                                                           

    if _is_binary(b_module_data):

        module_substyle = module_style = 'binary'

    elif REPLACER in b_module_data:

                                                                                

                                                                      

        module_style = 'new'

        module_substyle = 'python'

        b_module_data = b_module_data.replace(REPLACER, b'from ansible.module_utils.basic import *')

    elif NEW_STYLE_PYTHON_MODULE_RE.search(b_module_data):

        module_style = 'new'

        module_substyle = 'python'

    elif REPLACER_WINDOWS in b_module_data:

        module_style = 'new'

        module_substyle = 'powershell'

        b_module_data = b_module_data.replace(REPLACER_WINDOWS, b'#AnsibleRequires -PowerShell Ansible.ModuleUtils.Legacy')

    elif re.search(b'#Requires -Module', b_module_data, re.IGNORECASE)
            or re.search(b'#Requires -Version', b_module_data, re.IGNORECASE)
            or re.search(b'#AnsibleRequires -(OSVersion|PowerShell|CSharpUtil|Wrapper)', b_module_data, re.IGNORECASE):

        module_style = 'new'

        module_substyle = 'powershell'

    elif REPLACER_JSONARGS in b_module_data:

        module_style = 'new'

        module_substyle = 'jsonargs'

    elif b'WANT_JSON' in b_module_data:

        module_substyle = module_style = 'non_native_want_json'



    shebang = None

                                                                                   

                                                         

    if module_style in ('old', 'non_native_want_json', 'binary'):

        return _BuiltModule(

            b_module_data=b_module_data,

            module_style=module_style,

            shebang=shebang,

            serialization_profile='legacy',

        )



    output = BytesIO()



    try:

        remote_module_fqn = _get_ansible_module_fqn(module_path)

    except ValueError:

                                                                             

                                                                                  

                                                                                 

                                                                                   

                            

        display.debug('ANSIBALLZ: Could not determine module FQN')

                                                                                                                                                     

                                                                                                                                

        remote_module_fqn = 'ansible.legacy.%s' % module_name



    if module_substyle == 'python':

        date_time = datetime.datetime.now(datetime.timezone.utc)



        if date_time.year < 1980:

            raise AnsibleError(f'Cannot create zipfile due to pre-1980 configured date: {date_time}')



        try:

            compression_method = getattr(zipfile, module_compression)

        except AttributeError:

            display.warning(u'Bad module compression string specified: %s.  Using ZIP_STORED (no compression)' % module_compression)

            compression_method = zipfile.ZIP_STORED



        extension_manager = _builder.ExtensionManager.create(task_vars=task_vars)

        extension_key = '~'.join(extension_manager.extension_names) if extension_manager.extension_names else 'none'

        lookup_path = os.path.join(C.DEFAULT_LOCAL_TMP, 'ansiballz_cache')                              

        cached_module_filename = os.path.join(lookup_path, '-'.join((remote_module_fqn, module_compression, extension_key)))



        os.makedirs(os.path.dirname(cached_module_filename), exist_ok=True)



        cached_module: _CachedModule | None = None



                                                                          

        if os.path.exists(cached_module_filename):

            display.debug('ANSIBALLZ: using cached module: %s' % cached_module_filename)

            cached_module = _CachedModule.load(cached_module_filename)

        else:

            display.debug('ANSIBALLZ: Acquiring lock')

            lock_path = f'{cached_module_filename}.lock'

            with _locking.named_mutex(lock_path):

                display.debug(f'ANSIBALLZ: Lock acquired: {lock_path}')

                                                                            

                                      

                if not os.path.exists(cached_module_filename):

                    display.debug('ANSIBALLZ: Creating module')

                                                

                    zipoutput = BytesIO()

                    zf = zipfile.ZipFile(zipoutput, mode='w', compression=compression_method)



                                                                                                                

                    module_metadata = recursive_finder(

                        module_name,

                        remote_module_fqn,

                        Origin(path=module_path).tag(b_module_data),

                        zf,

                        date_time,

                        extension_manager,

                    )



                    display.debug('ANSIBALLZ: Writing module into payload')

                    _add_module_to_zip(zf, date_time, remote_module_fqn, b_module_data, module_path, extension_manager)



                    zf.close()

                    zip_data = base64.b64encode(zipoutput.getvalue())



                                                                              

                                                                           

                                   

                    os.makedirs(lookup_path, exist_ok=True)

                    display.debug('ANSIBALLZ: Writing module')

                    cached_module = _CachedModule(zip_data=zip_data, metadata=module_metadata, source_mapping=extension_manager.source_mapping)

                    cached_module.dump(cached_module_filename)

                    display.debug('ANSIBALLZ: Done creating module')



            if not cached_module:

                display.debug('ANSIBALLZ: Reading module after lock')

                                                                          

                                                                       

                                            

                try:

                    cached_module = _CachedModule.load(cached_module_filename)

                except OSError as ex:

                    raise AnsibleError('A different worker process failed to create module file. '

                                       'Look at traceback for that process for debugging information.') from ex



        o_interpreter, o_args = _extract_interpreter(b_module_data)

        if o_interpreter is None:

            o_interpreter = u'/usr/bin/python'



        shebang, interpreter = _get_shebang(o_interpreter, task_vars, templar, o_args, remote_is_local=remote_is_local)



                                                                                                                

        rlimit_nofile = C.config.get_config_value('PYTHON_MODULE_RLIMIT_NOFILE', variables=task_vars)



        if not isinstance(rlimit_nofile, int):

            rlimit_nofile = int(templar._engine.template(rlimit_nofile, options=TemplateOptions(value_for_omit=0)))



        if not isinstance(cached_module.metadata, ModuleMetadataV1):

            raise NotImplementedError()



        params = dict(ANSIBLE_MODULE_ARGS=module_args,)

        encoder = get_module_encoder(cached_module.metadata.serialization_profile, Direction.CONTROLLER_TO_MODULE)



        try:

            encoded_params = json.dumps(params, cls=encoder)

        except TypeError as ex:

            raise AnsibleError(f'Failed to serialize arguments for the {module_name!r} module.') from ex



        extension_manager.source_mapping = cached_module.source_mapping



        code = _get_ansiballz_code(shebang)

        args = dict(

            ansible_module=module_name,

            module_fqn=remote_module_fqn,

            profile=cached_module.metadata.serialization_profile,

            date_time=date_time,

            rlimit_nofile=rlimit_nofile,

            params=encoded_params,

            extensions=extension_manager.get_extensions(),

            zip_data=to_text(cached_module.zip_data),

        )



        args_string = '\n'.join(f'{key}={value!r},' for key, value in args.items())



        wrapper = f"""{code}


if __name__ == "__main__":
    _ansiballz_main(
{args_string}
)
"""



        output.write(to_bytes(wrapper))



        module_metadata = cached_module.metadata

        b_module_data = output.getvalue()



    elif module_substyle == 'powershell':

        module_metadata = ModuleMetadataV1(serialization_profile='legacy')                                                                       



                                                                       

                                                                        

                                                                       

                              

        shebang = '#!powershell'

                                                                                

               

        b_module_data = ps_manifest._create_powershell_wrapper(

            name=remote_module_fqn,

            module_data=b_module_data,

            module_path=module_path,

            module_args=module_args,

            environment=environment,

            async_timeout=async_timeout,

            become_plugin=become_plugin,

            substyle=module_substyle,

            task_vars=task_vars,

            profile=module_metadata.serialization_profile,

        )



    elif module_substyle == 'jsonargs':

        encoder = get_module_encoder('legacy', Direction.CONTROLLER_TO_MODULE)

        module_args_json = to_bytes(json.dumps(module_args, cls=encoder))



                                                                     

                                                                            

                                                                        

                                                                          

                                             

        python_repred_args = to_bytes(repr(module_args_json))

        b_module_data = b_module_data.replace(REPLACER_VERSION, to_bytes(repr(__version__)))

        b_module_data = b_module_data.replace(REPLACER_COMPLEX, python_repred_args)

        b_module_data = b_module_data.replace(

            REPLACER_SELINUX,

            to_bytes(','.join(C.DEFAULT_SELINUX_SPECIAL_FS)))                              



                                                                           

        b_module_data = b_module_data.replace(REPLACER_JSONARGS, module_args_json)



        syslog_facility = task_vars.get(

            'ansible_syslog_facility',

            C.DEFAULT_SYSLOG_FACILITY)                              

        facility = b'syslog.' + to_bytes(syslog_facility, errors='surrogate_or_strict')

        b_module_data = b_module_data.replace(b'syslog.LOG_USER', facility)



        module_metadata = ModuleMetadataV1(serialization_profile='legacy')

    else:

        module_metadata = ModuleMetadataV1(serialization_profile='legacy')



    if not isinstance(module_metadata, ModuleMetadataV1):

        raise NotImplementedError(type(module_metadata))



    return _BuiltModule(

        b_module_data=b_module_data,

        module_style=module_style,

        shebang=shebang,

        serialization_profile=module_metadata.serialization_profile,

    )





def _extract_interpreter(b_module_data):

    



    interpreter = None

    args = []

    b_lines = b_module_data.split(b"\n", 1)

    if b_lines[0].startswith(b"#!"):

        b_shebang = b_lines[0].strip()



                                            

        cli_split = shlex.split(to_text(b_shebang[2:], errors='surrogate_or_strict'))



                              

        cli_split = [to_text(a, errors='surrogate_or_strict') for a in cli_split]

        interpreter = cli_split[0]

        args = cli_split[1:]



    return interpreter, args





def modify_module(

        *,

        module_name: str,

        module_path,

        module_args,

        templar,

        task_vars=None,

        module_compression='ZIP_STORED',

        async_timeout=0,

        become_plugin=None,

        environment=None,

        remote_is_local=False,

) -> _BuiltModule:

    

    task_vars = {} if task_vars is None else task_vars

    environment = {} if environment is None else environment



    with open(module_path, 'rb') as f:



                                   

        b_module_data = f.read()



    module_bits = _find_module_utils(

        module_name=module_name,

        b_module_data=b_module_data,

        module_path=module_path,

        module_args=module_args,

        task_vars=task_vars,

        templar=templar,

        module_compression=module_compression,

        async_timeout=async_timeout,

        become_plugin=become_plugin,

        environment=environment,

        remote_is_local=remote_is_local,

    )



    b_module_data = module_bits.b_module_data

    shebang = module_bits.shebang



    if module_bits.module_style == 'binary':

        return _BuiltModule(

            b_module_data=module_bits.b_module_data,

            module_style=module_bits.module_style,

            shebang=to_text(module_bits.shebang, nonstring='passthru'),

            serialization_profile=module_bits.serialization_profile,

        )

    elif shebang is None:

        interpreter, args = _extract_interpreter(b_module_data)

                                                         

        if interpreter is not None:



            shebang, new_interpreter = _get_shebang(interpreter, task_vars, templar, args, remote_is_local=remote_is_local)



                            

            b_lines = b_module_data.split(b"\n", 1)



            if interpreter != new_interpreter:

                b_lines[0] = to_bytes(shebang, errors='surrogate_or_strict', nonstring='passthru')



            b_module_data = b"\n".join(b_lines)



    return _BuiltModule(

        b_module_data=b_module_data,

        module_style=module_bits.module_style,

        shebang=shebang,

        serialization_profile=module_bits.serialization_profile,

    )





def _get_action_arg_defaults(action: str, task: Task, templar: TemplateEngine) -> dict[str, t.Any]:

    action_groups = task._parent._play._action_groups

    defaults = task.module_defaults



                                                     

    if action_groups is None:

        msg = (

            "Finding module_defaults for action %s. "

            "The caller has not passed the action_groups, so any "

            "that may include this action will be ignored."

        )

        display.warning(msg=msg)

        group_names = []

    else:

        group_names = action_groups.get(action, [])



    tmp_args: dict[str, t.Any] = {}

    module_defaults = {}



                                                                     

    if isinstance(defaults, list):

        for default in defaults:

            module_defaults.update(default)



    for default in module_defaults:

        if default.startswith('group/'):

            group_name = default.split('group/')[-1]

            if group_name in group_names:

                tmp_args.update(templar.resolve_to_container(module_defaults.get(f'group/{group_name}', {})))



                                     

    tmp_args.update(templar.resolve_to_container(module_defaults.get(action, {})))



    return tmp_args





def _apply_action_arg_defaults(action: str, task: Task, action_args: dict[str, t.Any], templar: Templar) -> dict[str, t.Any]:

    args = _get_action_arg_defaults(action, task, templar._engine)

    args.update(action_args)



    return args

