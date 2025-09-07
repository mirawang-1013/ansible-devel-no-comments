                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import os



from ansible import constants as C

from ansible.errors import AnsibleParserError, AnsibleUndefinedVariable, AnsibleAssertionError

from ansible.parsing.mod_args import ModuleArgsParser

from ansible.utils.display import Display

from ansible._internal._templating._engine import TemplateEngine



display = Display()





def load_list_of_blocks(ds, play, parent_block=None, role=None, task_include=None, use_handlers=False, variable_manager=None, loader=None):

    



                                                                  

    from ansible.playbook.block import Block



    if not isinstance(ds, (list, type(None))):

        raise AnsibleAssertionError('%s should be a list or None but is %s' % (ds, type(ds)))



    block_list = []

    if ds:

        count = iter(range(len(ds)))

        for i in count:

            block_ds = ds[i]

                                                                                

                                                                                   

                                                                               

            implicit_blocks = []

            while block_ds is not None and not Block.is_block(block_ds):

                implicit_blocks.append(block_ds)

                i += 1

                                                          

                next(count, None)

                try:

                    block_ds = ds[i]

                except IndexError:

                    block_ds = None



                                                                                        

            for b in (implicit_blocks, block_ds):

                if b:

                    block_list.append(

                        Block.load(

                            b,

                            play=play,

                            parent_block=parent_block,

                            role=role,

                            task_include=task_include,

                            use_handlers=use_handlers,

                            variable_manager=variable_manager,

                            loader=loader,

                        )

                    )



    return block_list





def load_list_of_tasks(ds, play, block=None, role=None, task_include=None, use_handlers=False, variable_manager=None, loader=None):

    



                                                                  

    from ansible.playbook.block import Block

    from ansible.playbook.handler import Handler

    from ansible.playbook.task import Task

    from ansible.playbook.task_include import TaskInclude

    from ansible.playbook.role_include import IncludeRole

    from ansible.playbook.handler_task_include import HandlerTaskInclude



    if not isinstance(ds, list):

        raise AnsibleAssertionError('The ds (%s) should be a list but was a %s' % (ds, type(ds)))



    task_list = []

    for task_ds in ds:

        if not isinstance(task_ds, dict):

            raise AnsibleAssertionError('The ds (%s) should be a dict but was a %s' % (ds, type(ds)))



        if 'block' in task_ds:

            if use_handlers:

                raise AnsibleParserError("Using a block as a handler is not supported.", obj=task_ds)

            task = Block.load(

                task_ds,

                play=play,

                parent_block=block,

                role=role,

                task_include=task_include,

                use_handlers=use_handlers,

                variable_manager=variable_manager,

                loader=loader,

            )

            task_list.append(task)

        else:

            args_parser = ModuleArgsParser(task_ds)

            try:

                (action, args, delegate_to) = args_parser.parse(skip_action_validation=True)

            except AnsibleParserError as ex:

                                                                                                   

                                                                    

                if ex.obj is not None:

                    raise

                                                                                     

                                                                                  

                                                                                          

                raise AnsibleParserError("Error loading tasks.", obj=task_ds) from ex



            if action in C._ACTION_ALL_INCLUDE_IMPORT_TASKS:



                if use_handlers:

                    include_class = HandlerTaskInclude

                else:

                    include_class = TaskInclude



                task = include_class.load(

                    task_ds,

                    block=block,

                    role=role,

                    task_include=None,

                    variable_manager=variable_manager,

                    loader=loader

                )



                all_vars = variable_manager.get_vars(play=play, task=task)

                templar = TemplateEngine(loader=loader, variables=all_vars)



                                                                    

                if action in C._ACTION_IMPORT_TASKS:

                    if task.loop is not None:

                        raise AnsibleParserError("You cannot use loops on 'import_tasks' statements. You should use 'include_tasks' instead.", obj=task_ds)



                                                                       

                    task.statically_loaded = True



                                                                                       

                                                                                

                    parent_include = block

                    cumulative_path = None



                    found = False

                    subdir = 'tasks'

                    if use_handlers:

                        subdir = 'handlers'

                    while parent_include is not None:

                        if not isinstance(parent_include, TaskInclude):

                            parent_include = parent_include._parent

                            continue

                        parent_include.post_validate(templar=templar)

                        parent_include_dir = os.path.dirname(parent_include.args.get('_raw_params'))

                        if cumulative_path is None:

                            cumulative_path = parent_include_dir

                        elif not os.path.isabs(cumulative_path):

                            cumulative_path = os.path.join(parent_include_dir, cumulative_path)

                        include_target = templar.template(task.args['_raw_params'])

                        if task._role:

                            new_basedir = os.path.join(task._role._role_path, subdir, cumulative_path)

                            include_file = loader.path_dwim_relative(new_basedir, subdir, include_target)

                        else:

                            include_file = loader.path_dwim_relative(loader.get_basedir(), cumulative_path, include_target)



                        if os.path.exists(include_file):

                            found = True

                            break

                        else:

                            parent_include = parent_include._parent



                    if not found:

                        try:

                            include_target = templar.template(task.args['_raw_params'])

                        except AnsibleUndefinedVariable as ex:

                            raise AnsibleParserError(

                                message=f"Error when evaluating variable in import path {task.args['_raw_params']!r}.",

                                help_text="When using static imports, ensure that any variables used in their names are defined in vars/vars_files\n"

                                "or extra-vars passed in from the command line. Static imports cannot use variables from facts or inventory\n"

                                "sources like group or host vars.",

                                obj=task_ds,

                            ) from ex

                        if task._role:

                            include_file = loader.path_dwim_relative(task._role._role_path, subdir, include_target)

                        else:

                            include_file = loader.path_dwim(include_target)



                    data = loader.load_from_file(include_file, trusted_as_template=True)

                    if not data:

                        display.warning('file %s is empty and had no tasks to include' % include_file)

                        continue

                    elif not isinstance(data, list):

                        raise AnsibleParserError("included task files must contain a list of tasks", obj=data)



                                                                                          

                                                                                           

                                                                                            

                                                                                      

                    display.vv("statically imported: %s" % include_file)



                    ti_copy = task.copy(exclude_parent=True)

                    ti_copy._parent = block

                    included_blocks = load_list_of_blocks(

                        data,

                        play=play,

                        parent_block=None,

                        task_include=ti_copy,

                        role=role,

                        use_handlers=use_handlers,

                        loader=loader,

                        variable_manager=variable_manager,

                    )



                                                                                  

                                                                                  

                    if use_handlers:

                        for b in included_blocks:

                            task_list.extend(b.block)

                    else:

                        task_list.extend(included_blocks)

                else:

                    task_list.append(task)



            elif action in C._ACTION_ALL_PROPER_INCLUDE_IMPORT_ROLES:

                if use_handlers:

                    raise AnsibleParserError(f"Using '{action}' as a handler is not supported.", obj=task_ds)



                ir = IncludeRole.load(

                    task_ds,

                    block=block,

                    role=role,

                    task_include=None,

                    variable_manager=variable_manager,

                    loader=loader,

                )



                if action in C._ACTION_IMPORT_ROLE:

                    if ir.loop is not None:

                        raise AnsibleParserError("You cannot use loops on 'import_role' statements. You should use 'include_role' instead.", obj=task_ds)



                                                                       

                    ir.statically_loaded = True



                                                           

                    all_vars = variable_manager.get_vars(play=play, task=ir)

                    templar = TemplateEngine(loader=loader, variables=all_vars)

                    ir.post_validate(templar=templar)

                    ir._role_name = templar.template(ir._role_name)



                                                    

                    blocks, dummy = ir.get_block_list(variable_manager=variable_manager, loader=loader)

                    task_list.extend(blocks)

                else:

                                                                             

                    task_list.append(ir)

            else:

                if use_handlers:

                    task = Handler.load(task_ds, block=block, role=role, task_include=task_include, variable_manager=variable_manager, loader=loader)

                    if task._get_meta() == "end_role":

                        raise AnsibleParserError("Cannot execute 'end_role' from a handler", obj=task)

                else:

                    task = Task.load(task_ds, block=block, role=role, task_include=task_include, variable_manager=variable_manager, loader=loader)

                    if task._get_meta() == "end_role" and role is None:

                        raise AnsibleParserError("Cannot execute 'end_role' from outside of a role", obj=task)



                task_list.append(task)



    return task_list





def load_list_of_roles(ds, play, current_role_path=None, variable_manager=None, loader=None, collection_search_list=None):

    

                                                                  

    from ansible.playbook.role.include import RoleInclude



    if not isinstance(ds, list):

        raise AnsibleAssertionError('ds (%s) should be a list but was a %s' % (ds, type(ds)))



    roles = []

    for role_def in ds:

        i = RoleInclude.load(role_def, play=play, current_role_path=current_role_path, variable_manager=variable_manager,

                             loader=loader, collection_list=collection_search_list)

        roles.append(i)



    return roles

