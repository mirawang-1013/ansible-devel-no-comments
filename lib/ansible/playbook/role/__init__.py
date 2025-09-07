                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import os

import typing as _t



from collections.abc import Container, Mapping, Set, Sequence

from types import MappingProxyType



from ansible import constants as C

from ansible.errors import AnsibleError, AnsibleParserError, AnsibleAssertionError

from ansible.module_utils.common.sentinel import Sentinel

from ansible.module_utils.common.text.converters import to_text

from ansible.playbook.base import Base

from ansible.playbook.collectionsearch import CollectionSearch

from ansible.playbook.conditional import Conditional

from ansible.playbook.delegatable import Delegatable

from ansible.playbook.helpers import load_list_of_blocks

from ansible.playbook.role.metadata import RoleMetadata

from ansible.playbook.taggable import Taggable

from ansible.plugins.loader import add_all_plugin_dirs

from ansible.utils.collection_loader import AnsibleCollectionConfig

from ansible.utils.display import Display

from ansible.utils.path import is_subpath

from ansible.utils.vars import combine_vars



                                                                                                  

                                                                                                  

                                                                                                               

                   

                                                     

                                                              

if _t.TYPE_CHECKING:

    from ansible.playbook.block import Block

    from ansible.playbook.play import Play



__all__ = ['Role', 'hash_params']



_display = Display()





def hash_params(params):

    



    _display.deprecated(

        msg="The hash_params function is deprecated as its consumers have moved to internal alternatives",

        version='2.24',

        help_text='Contact the plugin author to update their code',

    )

                                                                      

                                                                            

                       

    if isinstance(params, Container) and not isinstance(params, (str, bytes)):

        if isinstance(params, Mapping):

            try:

                                                                   

                new_params = frozenset(params.items())

            except TypeError:

                new_params = set()

                for k, v in params.items():

                                                  

                    new_params.add((k, hash_params(v)))

                new_params = frozenset(new_params)



        elif isinstance(params, (Set, Sequence)):

            try:

                                                                   

                new_params = frozenset(params)

            except TypeError:

                new_params = set()

                for v in params:

                                                  

                    new_params.add(hash_params(v))

                new_params = frozenset(new_params)

        else:

                                   

            new_params = frozenset(params)

        return new_params



                                                                            

                                     

    return frozenset((params,))





class Role(Base, Conditional, Taggable, CollectionSearch, Delegatable):



    def __init__(self,

                 play: Play = None,

                 from_files: dict[str, list[str]] = None,

                 from_include: bool = False,

                 validate: bool = True,

                 public: bool = None,

                 static: bool = True) -> None:

        self._role_name: str = None

        self._role_path: str = None

        self._role_collection: str = None

        self._role_params: dict[str, dict[str, str]] = dict()

        self._loader = None

        self.static: bool = static



                                                                                                   

                                                            

        if public is None:

            global_private, origin = C.config.get_config_value_and_origin('DEFAULT_PRIVATE_ROLE_VARS')

            if origin == 'default':

                self.public = static

            else:

                self.public = not global_private

        else:

            self.public = public



        self._metadata: RoleMetadata = RoleMetadata()

        self._play: Play = play

        self._parents: list[Role] = []

        self._dependencies: list[Role] = []

        self._all_dependencies: list[Role] | None = None

        self._task_blocks: list[Block] = []

        self._handler_blocks: list[Block] = []

        self._compiled_handler_blocks: list[Block] | None = None

        self._default_vars: dict[str, str] | None = dict()

        self._role_vars: dict[str, str] | None = dict()

        self._had_task_run: dict[str, bool] = dict()

        self._completed: dict[str, bool] = dict()

        self._should_validate: bool = validate



        if from_files is None:

            from_files = {}

        self._from_files: dict[str, list[str]] = from_files



                                                                          

        self.from_include: bool = from_include



        self._hash = None



        super(Role, self).__init__()



    def __repr__(self):

        return self.get_name()



    def get_name(self, include_role_fqcn=True):

        if include_role_fqcn:

            return '.'.join(x for x in (self._role_collection, self._role_name) if x)

        return self._role_name



    def get_role_path(self):

                                                        

        return os.path.realpath(self._role_path)



    def _get_hash_dict(self):

        if self._hash:

            return self._hash

        self._hash = MappingProxyType(

            {

                'name': self.get_name(),

                'path': self.get_role_path(),

                'params': MappingProxyType(self.get_role_params()),

                'when': self.when,

                'tags': self.tags,

                'from_files': MappingProxyType(self._from_files),

                'vars': MappingProxyType(self.vars),

                'from_include': self.from_include,

            }

        )

        return self._hash



    def __eq__(self, other):

        if not isinstance(other, Role):

            return False



        return self._get_hash_dict() == other._get_hash_dict()



    @staticmethod

    def load(role_include, play, parent_role=None, from_files=None, from_include=False, validate=True, public=None, static=True):

        if from_files is None:

            from_files = {}

        try:

                                                                                     

                                                                                              

                          

                                                                 

            r = Role(play=play, from_files=from_files, from_include=from_include, validate=validate, public=public, static=static)

            r._load_role_data(role_include, parent_role=parent_role)



            role_path = r.get_role_path()

            if role_path not in play.role_cache:

                play.role_cache[role_path] = []



                                                                                                            

                                    

            if r not in play.role_cache[role_path]:

                play.role_cache[role_path].append(r)



            return r



        except RecursionError as ex:

            raise AnsibleError("A recursion loop was detected with the roles specified. Make sure child roles do not have dependencies on parent roles",

                               obj=role_include._ds) from ex



    def _load_role_data(self, role_include, parent_role=None):

        self._role_name = role_include.role

        self._role_path = role_include.get_role_path()

        self._role_collection = role_include._role_collection

        self._role_params = role_include.get_role_params()

        self._variable_manager = role_include.get_variable_manager()

        self._loader = role_include.get_loader()



        if parent_role:

            self.add_parent(parent_role)



                                                             

                                                        

        for attr_name in self.fattributes:

            setattr(self, f'_{attr_name}', getattr(role_include, f'_{attr_name}', Sentinel))



                                                        

        self._role_vars = self._load_role_yaml('vars', main=self._from_files.get('vars'), allow_dir=True)

        if self._role_vars is None:

            self._role_vars = {}

        elif not isinstance(self._role_vars, Mapping):

            raise AnsibleParserError("The vars/main.yml file for role '%s' must contain a dictionary of variables" % self._role_name)



        self._default_vars = self._load_role_yaml('defaults', main=self._from_files.get('defaults'), allow_dir=True)

        if self._default_vars is None:

            self._default_vars = {}

        elif not isinstance(self._default_vars, Mapping):

            raise AnsibleParserError("The defaults/main.yml file for role '%s' must contain a dictionary of variables" % self._role_name)



                                                    

        metadata = self._load_role_yaml('meta')

        if metadata:

            self._metadata = RoleMetadata.load(metadata, owner=self, variable_manager=self._variable_manager, loader=self._loader)

            self._dependencies = self._load_dependencies()



                                                                                                      

                                                                                                 

        self.collections = []



                                                                                                                              

                                                            

        if self._role_collection:                                    

            self.collections.insert(0, self._role_collection)

        else:                                                                         

            default_collection = AnsibleCollectionConfig.default_collection

            if default_collection:

                self.collections.insert(0, default_collection)

                                                                                                

            add_all_plugin_dirs(self._role_path)



                                                                                        

        if self._metadata.collections:

            self.collections.extend((c for c in self._metadata.collections if c not in self.collections))



                                                                                                                 

        if self.collections:

                                                                                              

            default_append_collection = 'ansible.builtin' if self._role_collection else 'ansible.legacy'

            if 'ansible.builtin' not in self.collections and 'ansible.legacy' not in self.collections:

                self.collections.append(default_append_collection)



        task_data = self._load_role_yaml('tasks', main=self._from_files.get('tasks'))



        if self._should_validate:

            role_argspecs = self._get_role_argspecs()

            task_data = self._prepend_validation_task(task_data, role_argspecs)



        if task_data:

            try:

                self._task_blocks = load_list_of_blocks(task_data, play=self._play, role=self, loader=self._loader, variable_manager=self._variable_manager)

            except AssertionError as ex:

                raise AnsibleParserError(f"The tasks/main.yml file for role {self._role_name!r} must contain a list of tasks.", obj=task_data) from ex



        handler_data = self._load_role_yaml('handlers', main=self._from_files.get('handlers'))

        if handler_data:

            try:

                self._handler_blocks = load_list_of_blocks(handler_data, play=self._play, role=self, use_handlers=True, loader=self._loader,

                                                           variable_manager=self._variable_manager)

            except AssertionError as ex:

                raise AnsibleParserError(f"The handlers/main.yml file for role {self._role_name!r} must contain a list of tasks.",

                                         obj=handler_data) from ex



    def _get_role_argspecs(self):

        

        base_argspec_path = os.path.join(self._role_path, 'meta', 'argument_specs')



        for ext in C.YAML_FILENAME_EXTENSIONS:

            full_path = base_argspec_path + ext

            if self._loader.path_exists(full_path):

                                                                            

                argument_specs = self._load_role_yaml('meta', main='argument_specs')

                try:

                    return argument_specs.get('argument_specs') or {}

                except AttributeError:

                    return {}



                                                                                  

                                                                                 

                                                                             

        return getattr(self._metadata, 'argument_specs', {})



    def _prepend_validation_task(self, task_data, argspecs):

        

        if argspecs:

                                                                                          

                                                                                    

            entrypoint = self._from_files.get('tasks', 'main')

            entrypoint_arg_spec = argspecs.get(entrypoint)



            if entrypoint_arg_spec:

                validation_task = self._create_validation_task(entrypoint_arg_spec, entrypoint)



                                                                                                            

                                                                                                                        

                                             

                if not task_data:

                    task_data = []

                task_data.insert(0, validation_task)

        return task_data



    def _create_validation_task(self, argument_spec, entrypoint_name):

        



                                                                                                    

        task_name = "Validating arguments against arg spec '%s'" % entrypoint_name

        if 'short_description' in argument_spec:

            task_name = task_name + ' - ' + argument_spec['short_description']



        return {

            'action': 'ansible.builtin.validate_argument_spec',

            'args': {

                                                                                

                'argument_spec': argument_spec.get('options', {}),

                'provided_arguments': self._role_params,

                'validate_args_context': {

                    'type': 'role',

                    'name': self._role_name,

                    'argument_spec_name': entrypoint_name,

                    'path': self._role_path

                },

            },

            'name': task_name,

            'tags': ['always'],

        }



    def _load_role_yaml(self, subdir, main=None, allow_dir=False):

        

        data = None

        file_path = os.path.join(self._role_path, subdir)

        if self._loader.path_exists(file_path) and self._loader.is_directory(file_path):

                                                                                           

            extensions = ['.yml', '.yaml', '.json']                                                



                                                                                                   

                                                                            

            if main is None:

                _main = 'main'

                extensions.append('')

            else:

                _main = main

                extensions.insert(0, '')



                                                                                                             

            found_files = self._loader.find_vars_files(file_path, _main, extensions, allow_dir)

            if found_files:

                for found in found_files:



                    if not is_subpath(found, file_path):

                        raise AnsibleParserError("Failed loading '%s' for role (%s) as it is not inside the expected role path: '%s'" %

                                                 (to_text(found), self._role_name, to_text(file_path)))



                    new_data = self._loader.load_from_file(found, trusted_as_template=True)

                    if new_data:

                        if data is not None and isinstance(new_data, Mapping):

                            data = combine_vars(data, new_data)

                        else:

                            data = new_data



                                                                                   

                        if not allow_dir:

                            break



            elif main is not None:

                                                                                      

                raise AnsibleParserError("Could not find specified file in role: %s/%s" % (subdir, main))



        return data



    def _load_dependencies(self):

        



        deps = []

        for role_include in self._metadata.dependencies:

            r = Role.load(role_include, play=self._play, parent_role=self, static=self.static)

            deps.append(r)



        return deps



                     



    def add_parent(self, parent_role):

        

        if not isinstance(parent_role, Role):

            raise AnsibleAssertionError()



        if parent_role not in self._parents:

            self._parents.append(parent_role)



    def get_parents(self):

        return self._parents



    def get_dep_chain(self):

        dep_chain = []

        for parent in self._parents:

            dep_chain.extend(parent.get_dep_chain())

            dep_chain.append(parent)

        return dep_chain



    def get_default_vars(self, dep_chain=None):

        dep_chain = [] if dep_chain is None else dep_chain



        default_vars = dict()

        for dep in self.get_all_dependencies():

            default_vars = combine_vars(default_vars, dep.get_default_vars())

        if dep_chain:

            for parent in dep_chain:

                default_vars = combine_vars(default_vars, parent._default_vars)

        default_vars = combine_vars(default_vars, self._default_vars)

        return default_vars



    def get_inherited_vars(self, dep_chain=None, only_exports=False):

        dep_chain = [] if dep_chain is None else dep_chain



        inherited_vars = dict()



        if dep_chain:

            for parent in dep_chain:

                if not only_exports:

                    inherited_vars = combine_vars(inherited_vars, parent.vars)

                inherited_vars = combine_vars(inherited_vars, parent._role_vars)

        return inherited_vars



    def get_role_params(self, dep_chain=None):

        dep_chain = [] if dep_chain is None else dep_chain



        params = {}

        if dep_chain:

            for parent in dep_chain:

                params = combine_vars(params, parent._role_params)

        params = combine_vars(params, self._role_params)

        return params



    def get_vars(self, dep_chain=None, include_params=True, only_exports=False):

        dep_chain = [] if dep_chain is None else dep_chain



        all_vars = {}



                                            

                                                                 

        all_vars = self.get_inherited_vars(dep_chain, only_exports=only_exports)



                                                       

        seen = []

        for dep in self.get_all_dependencies():

                                                                                                                      

                                                                                                                 

            if dep not in seen:

                                                       

                all_vars = combine_vars(all_vars, dep.get_vars(include_params=False, only_exports=True))

                seen.append(dep)



                                             

        all_vars = combine_vars(all_vars, self._role_vars)



        if not only_exports:

                                                                                                   

            if include_params:

                                              

                all_vars = combine_vars(all_vars, self.get_role_params(dep_chain=dep_chain))



                                                                                                   

            all_vars = combine_vars(all_vars, self.vars)



        return all_vars



    def get_direct_dependencies(self):

        return self._dependencies[:]



    def get_all_dependencies(self):

        

        if self._all_dependencies is None:



            self._all_dependencies = []

            for dep in self.get_direct_dependencies():

                for child_dep in dep.get_all_dependencies():

                    self._all_dependencies.append(child_dep)

                self._all_dependencies.append(dep)



        return self._all_dependencies



    def get_task_blocks(self):

        return self._task_blocks[:]



    def get_handler_blocks(self, play, dep_chain=None):

                                                                               

                                                                                         

         

                                                                                           

                                                                               

        if self._compiled_handler_blocks:

            return self._compiled_handler_blocks



        self._compiled_handler_blocks = block_list = []



                                          

        if dep_chain is None:

            dep_chain = []

        new_dep_chain = dep_chain + [self]



        for dep in self.get_direct_dependencies():

            dep_blocks = dep.get_handler_blocks(play=play, dep_chain=new_dep_chain)

            block_list.extend(dep_blocks)



        for task_block in self._handler_blocks:

            new_task_block = task_block.copy()

            new_task_block._dep_chain = new_dep_chain

            new_task_block._play = play

            block_list.append(new_task_block)



        return block_list



    def has_run(self, host):

        



        return host.name in self._completed



    def compile(self, play, dep_chain=None):

        

        from ansible.playbook.block import Block

        from ansible.playbook.task import Task



        block_list = []



                                          

        if dep_chain is None:

            dep_chain = []

        new_dep_chain = dep_chain + [self]



        deps = self.get_direct_dependencies()

        for dep in deps:

            dep_blocks = dep.compile(play=play, dep_chain=new_dep_chain)

            block_list.extend(dep_blocks)



        for task_block in self._task_blocks:

            new_task_block = task_block.copy()

            new_task_block._dep_chain = new_dep_chain

            new_task_block._play = play

            block_list.append(new_task_block)



        eor_block = Block(play=play)

        eor_block._loader = self._loader

        eor_block._role = self

        eor_block._variable_manager = self._variable_manager

        eor_block.run_once = False



        eor_task = Task(block=eor_block)

        eor_task._role = self

        eor_task.action = 'meta'

        eor_task.args = {'_raw_params': 'role_complete'}

        eor_task.implicit = True

        eor_task.tags = ['always']

        eor_task.when = True



        eor_block.block = [eor_task]

        block_list.append(eor_block)



        return block_list



    def serialize(self, include_deps=True):

        res = super(Role, self).serialize()



        res['_role_name'] = self._role_name

        res['_role_path'] = self._role_path

        res['_role_vars'] = self._role_vars

        res['_role_params'] = self._role_params

        res['_default_vars'] = self._default_vars

        res['_had_task_run'] = self._had_task_run.copy()

        res['_completed'] = self._completed.copy()



        res['_metadata'] = self._metadata.serialize()



        if include_deps:

            deps = []

            for role in self.get_direct_dependencies():

                deps.append(role.serialize())

            res['_dependencies'] = deps



        parents = []

        for parent in self._parents:

            parents.append(parent.serialize(include_deps=False))

        res['_parents'] = parents



        return res



    def deserialize(self, data, include_deps=True):

        self._role_name = data.get('_role_name', '')

        self._role_path = data.get('_role_path', '')

        self._role_vars = data.get('_role_vars', dict())

        self._role_params = data.get('_role_params', dict())

        self._default_vars = data.get('_default_vars', dict())

        self._had_task_run = data.get('_had_task_run', dict())

        self._completed = data.get('_completed', dict())



        if include_deps:

            deps = []

            for dep in data.get('_dependencies', []):

                r = Role()

                r.deserialize(dep)

                deps.append(r)

            setattr(self, '_dependencies', deps)



        parent_data = data.get('_parents', [])

        parents = []

        for parent in parent_data:

            r = Role()

            r.deserialize(parent, include_deps=False)

            parents.append(r)

        setattr(self, '_parents', parents)



        metadata_data = data.get('_metadata')

        if metadata_data:

            m = RoleMetadata()

            m.deserialize(metadata_data)

            self._metadata = m



        super(Role, self).deserialize(data)



    def set_loader(self, loader):

        self._loader = loader

        for parent in self._parents:

            parent.set_loader(loader)

        for dep in self.get_direct_dependencies():

            dep.set_loader(loader)

