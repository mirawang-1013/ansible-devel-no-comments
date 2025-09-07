                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import os



from ansible.module_utils.common.text.converters import to_bytes

from ansible.playbook.attribute import NonInheritableFieldAttribute

from ansible.playbook.base import Base

from ansible.playbook.conditional import Conditional

from ansible.playbook.taggable import Taggable

from ansible.utils.collection_loader import AnsibleCollectionConfig

from ansible.utils.collection_loader._collection_finder import _get_collection_name_from_path, _get_collection_playbook_path

from ansible._internal._templating._engine import TemplateEngine

from ansible.errors import AnsibleError

from ansible import constants as C





class PlaybookInclude(Base, Conditional, Taggable):



    import_playbook = NonInheritableFieldAttribute(isa='string', required=True)



    _post_validate_object = True                                                              



    def preprocess_data(self, ds):

        keys = {action for action in C._ACTION_IMPORT_PLAYBOOK if action in ds}



        if len(keys) != 1:

            raise AnsibleError(f'Found conflicting import_playbook actions: {", ".join(sorted(keys))}')



        key = next(iter(keys))



        ds['import_playbook'] = ds.pop(key)



        return ds



    @staticmethod

    def load(data, basedir, variable_manager=None, loader=None):

        return PlaybookInclude().load_data(ds=data, basedir=basedir, variable_manager=variable_manager, loader=loader)



    def load_data(self, ds, variable_manager=None, loader=None, basedir=None):

        



                                                

        from ansible.playbook import Playbook

        from ansible.playbook.play import Play



                                                                               

                                                                            

                          

        new_obj = super(PlaybookInclude, self).load_data(ds, variable_manager, loader)



        all_vars = self.vars.copy()



        if variable_manager:

            all_vars |= variable_manager.get_vars()



        templar = TemplateEngine(loader=loader, variables=all_vars)



        new_obj.post_validate(templar)



                                                   

        pb = Playbook(loader=loader)



        file_name = new_obj.import_playbook



                        

        resource = _get_collection_playbook_path(file_name)



        if resource is not None:

            playbook = resource[1]

            playbook_collection = resource[2]

        else:

                               

            playbook = file_name

            if not os.path.isabs(playbook):

                playbook = os.path.join(basedir, playbook)



                                                

            playbook_collection = _get_collection_name_from_path(playbook)



        if playbook_collection:

                                                                    

            AnsibleCollectionConfig.default_collection = playbook_collection

        else:

                                                                   

            AnsibleCollectionConfig.playbook_paths.append(os.path.dirname(os.path.abspath(to_bytes(playbook, errors='surrogate_or_strict'))))

                                                                          



        pb._load_playbook_data(file_name=playbook, variable_manager=variable_manager, vars=self.vars.copy())



                                                                                 

                                                                          

        for entry in pb._entries:



                                                                                

            if new_obj.when and isinstance(entry, Play):

                entry._included_conditional = new_obj.when[:]



            temp_vars = entry.vars | new_obj.vars

            param_tags = temp_vars.pop('tags', None)

            if param_tags is not None:

                entry.tags.extend(param_tags.split(','))

            entry.vars = temp_vars

            entry.tags = list(set(entry.tags).union(new_obj.tags))

            if entry._included_path is None:

                entry._included_path = os.path.dirname(playbook)



                                                                                    

                                                                                  

                                                   

            if new_obj.when:

                for task_block in (entry.pre_tasks + entry.roles + entry.tasks + entry.post_tasks):

                    task_block._when = new_obj.when[:] + task_block.when[:]



        return pb

