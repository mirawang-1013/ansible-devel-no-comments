                                                     

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



import os

import pathlib

import re

import shlex

import typing as _t



from ansible.errors import AnsibleError, AnsibleActionFail, AnsibleActionSkip

from ansible.executor.powershell import module_manifest as ps_manifest

from ansible.module_utils.common.text.converters import to_bytes, to_native, to_text

from ansible.plugins.action import ActionBase





class ActionModule(ActionBase):



    TRANSFERS_FILES = True



                                                                  

                                                  

    windows_absolute_path_detection = re.compile(r'^(?:[a-zA-Z]\:)?(\\|\/)')



    def run(self, tmp: str | None = None, task_vars: dict[str, _t.Any] | None = None) -> dict[str, _t.Any]:

        

        if task_vars is None:

            task_vars = dict()



        validation_result, new_module_args = self.validate_argument_spec(

            argument_spec={

                '_raw_params': {},

                'cmd': {'type': 'str'},

                'creates': {'type': 'str'},

                'removes': {'type': 'str'},

                'chdir': {'type': 'str'},

                'executable': {'type': 'str'},

            },

            required_one_of=[['_raw_params', 'cmd']],

            mutually_exclusive=[['_raw_params', 'cmd']],

        )



        super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



        try:

            creates = new_module_args['creates']

            if creates:

                                                                              

                                                                          

                                        

                if self._remote_file_exists(creates):

                    raise AnsibleActionSkip("%s exists, matching creates option" % creates)



            removes = new_module_args['removes']

            if removes:

                                                                              

                                                                          

                                        

                if not self._remote_file_exists(removes):

                    raise AnsibleActionSkip("%s does not exist, matching removes option" % removes)



                                                                               

                                                  

            chdir = new_module_args['chdir']

            if chdir:

                                                                 

                if getattr(self._connection._shell, "_IS_WINDOWS", False) and
                        not self.windows_absolute_path_detection.match(chdir):

                    raise AnsibleActionFail('chdir %s must be an absolute path for a Windows remote node' % chdir)

                                                       

                if not getattr(self._connection._shell, "_IS_WINDOWS", False) and not chdir.startswith('/'):

                    raise AnsibleActionFail('chdir %s must be an absolute path for a Unix-aware remote node' % chdir)



                                                                        

                                                                                        

                                                                          

            raw_params = new_module_args['_raw_params'] or new_module_args['cmd']

            parts = [to_text(s, errors='surrogate_or_strict') for s in shlex.split(raw_params.strip())]

            source = parts[0]



                                                                         

            executable = new_module_args['executable']

            if executable:

                executable = to_native(new_module_args['executable'], errors='surrogate_or_strict')

            try:

                source = self._loader.get_real_file(self._find_needle('files', source), decrypt=self._task.args.get('decrypt', True))

            except AnsibleError as e:

                raise AnsibleActionFail(to_native(e))



            if self._task.check_mode:

                                                                                

                                                                               

                if new_module_args['creates'] or new_module_args['removes']:

                    return dict(changed=True)

                                                                                          

                                                                                             

                else:

                    raise AnsibleActionSkip('Check mode is not supported for this task.', result=dict(changed=False))



                                                        

            tmp_src = self._connection._shell.join_path(self._connection._shell.tmpdir,

                                                        os.path.basename(source))



                                                                                      

                                                                                         

                                          

             

                                                                                            

                                                                                               

                                                            

            target_command = to_text(raw_params).strip().replace(parts[0], tmp_src)



            self._transfer_file(source, tmp_src)



                                                                                             

            self._fixup_perms2((self._connection._shell.tmpdir, tmp_src), execute=True)



                                                                             

            env_dict: dict[str, _t.Any] = {}

            env_string = self._compute_environment_string(env_dict)



            if executable:

                script_cmd = ' '.join([env_string, executable, target_command])

            else:

                script_cmd = ' '.join([env_string, target_command])



            script_cmd = self._connection._shell.wrap_for_exec(script_cmd)



            exec_data = None

                                                                              

                                              

            if getattr(self._connection._shell, "_IS_WINDOWS", False):

                                                                          

                pc = self._task

                exec_data = ps_manifest._create_powershell_wrapper(

                    name=f"ansible.builtin.script.{pathlib.Path(source).stem}",

                    module_data=to_bytes(script_cmd),

                    module_path=source,

                    module_args={},

                    environment=env_dict,

                    async_timeout=self._task.async_val,

                    become_plugin=self._connection.become,

                    substyle="script",

                    task_vars=task_vars,

                    profile='legacy',                                                                         

                )

                                                          

                                                                                                         

                                                       

                script_cmd = self._connection._shell.build_module_command(env_string='', shebang='#!powershell', cmd='')



                                                           

            result: dict[str, object] = dict(self._low_level_execute_command(cmd=script_cmd, in_data=exec_data, sudoable=True, chdir=chdir), changed=True)



            if 'rc' in result and result['rc'] != 0:

                result.update(msg='non-zero return code', failed=True)



            return result

        finally:

            self._remove_tmp_path(self._connection._shell.tmpdir)

