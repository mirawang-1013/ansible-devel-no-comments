                 

 

                               

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



import dataclasses

import os

import os.path

import re

import secrets

import shlex

import time



from ansible.errors import AnsibleError

from ansible.module_utils.common.text.converters import to_native

from ansible.plugins import AnsiblePlugin



_USER_HOME_PATH_RE = re.compile(r'^~[_.A-Za-z0-9][-_.A-Za-z0-9]*$')





@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)

class _ShellCommand:

    

    command: str

    input_data: bytes | None = None





class ShellBase(AnsiblePlugin):

    def __init__(self):



        super(ShellBase, self).__init__()



                                                        

                                                                         

                                                                                                                                          

        self.env = {}

        self.tmpdir = None

        self.executable = None



    def _normalize_system_tmpdirs(self):

                                                                                               

                                                                                                  

                                                    

        normalized_paths = [d.rstrip('/') for d in self.get_option('system_tmpdirs')]



                                                                                                 

                                                                  

        if not all(os.path.isabs(d) for d in normalized_paths):

            raise AnsibleError('The configured system_tmpdirs contains a relative path: {0}. All'

                               ' system_tmpdirs must be absolute'.format(to_native(normalized_paths)))



        self.set_option('system_tmpdirs', normalized_paths)



    def set_options(self, task_keys=None, var_options=None, direct=None):



        super(ShellBase, self).set_options(task_keys=task_keys, var_options=var_options, direct=direct)



                                                                                               

                                                                                         

                                                                                           

        try:

            self._normalize_system_tmpdirs()

        except KeyError:

            pass



    @staticmethod

    def _generate_temp_dir_name():

        return 'ansible-tmp-%s-%s-%s' % (time.time(), os.getpid(), secrets.randbelow(2**48))



    def env_prefix(self, **kwargs):

        return ' '.join(['%s=%s' % (k, self.quote(str(v))) for k, v in kwargs.items()])



    def join_path(self, *args):

        return os.path.join(*args)



                                                                                                               

    def get_remote_filename(self, pathname):

        base_name = os.path.basename(pathname.strip())

        return base_name.strip()



    def path_has_trailing_slash(self, path):

        return path.endswith('/')



    def chmod(self, paths, mode):

        cmd = ['chmod', mode]

        cmd.extend(paths)

        return self.join(cmd)



    def chown(self, paths, user):

        cmd = ['chown', user]

        cmd.extend(paths)

        return self.join(cmd)



    def chgrp(self, paths, group):

        cmd = ['chgrp', group]

        cmd.extend(paths)

        return self.join(cmd)



    def set_user_facl(self, paths, user, mode):

        

        cmd = ['setfacl', '-m', 'u:%s:%s' % (user, mode)]

        cmd.extend(paths)

        return self.join(cmd)



    def remove(self, path, recurse=False):

        path = self.quote(path)

        cmd = 'rm -f '

        if recurse:

            cmd += '-r '

        return cmd + "%s %s" % (path, self._SHELL_REDIRECT_ALLNULL)



    def exists(self, path):

        cmd = ['test', '-e', self.quote(path)]

        return ' '.join(cmd)



    def mkdtemp(

        self,

        basefile: str | None = None,

        system: bool = False,

        mode: int = 0o700,

        tmpdir: str | None = None,

    ) -> str:

        if not basefile:

            basefile = self.__class__._generate_temp_dir_name()



                                                                              

                                                            

                                                                                         

                                                 

                                                                                      

                                             

                                                                           

                                                                                   



        if system:

            if tmpdir:

                tmpdir = tmpdir.rstrip('/')



            if tmpdir in self.get_option('system_tmpdirs'):

                basetmpdir = tmpdir

            else:

                basetmpdir = self.get_option('system_tmpdirs')[0]

        else:

            if tmpdir is None:

                basetmpdir = self.get_option('remote_tmp')

            else:

                basetmpdir = tmpdir



        basetmp = self.join_path(basetmpdir, basefile)



                                                                                                      

        cmd = 'mkdir -p %s echo %s %s' % (self._SHELL_SUB_LEFT, basetmpdir, self._SHELL_SUB_RIGHT)

        cmd += '%s mkdir %s echo %s %s' % (self._SHELL_AND, self._SHELL_SUB_LEFT, basetmp, self._SHELL_SUB_RIGHT)

        cmd += ' %s echo %s=%s echo %s %s' % (self._SHELL_AND, basefile, self._SHELL_SUB_LEFT, basetmp, self._SHELL_SUB_RIGHT)



                                                                    

                                                      

        if mode:

            tmp_umask = 0o777 & ~mode

            cmd = '%s umask %o %s %s %s' % (self._SHELL_GROUP_LEFT, tmp_umask, self._SHELL_AND, cmd, self._SHELL_GROUP_RIGHT)



        return cmd



    def _mkdtemp2(

        self,

        basefile: str | None = None,

        system: bool = False,

        mode: int = 0o700,

        tmpdir: str | None = None,

    ) -> _ShellCommand:

        

        cmd = self.mkdtemp(basefile=basefile, system=system, mode=mode, tmpdir=tmpdir)

        return _ShellCommand(command=cmd, input_data=None)



    def expand_user(

        self,

        user_home_path: str,

        username: str = '',

    ) -> str:

        



                                                    

        if user_home_path != '~':

            if not _USER_HOME_PATH_RE.match(user_home_path):

                user_home_path = self.quote(user_home_path)

        elif username:

                                                                                

            user_home_path += username



        return 'echo %s' % user_home_path



    def _expand_user2(

        self,

        user_home_path: str,

        username: str = '',

    ) -> _ShellCommand:

        

        cmd = self.expand_user(user_home_path, username=username)

        return _ShellCommand(command=cmd, input_data=None)



    def pwd(self):

        

        return 'echo %spwd%s' % (self._SHELL_SUB_LEFT, self._SHELL_SUB_RIGHT)



    def build_module_command(self, env_string, shebang, cmd, arg_path=None):

        env_string = env_string.strip()

        if env_string:

            env_string += ' '



        if shebang is None:

            shebang = ''



        cmd_parts = [

            shebang.removeprefix('#!').strip(),

            cmd.strip(),

            arg_path,

        ]



        cleaned_up_cmd = self.join(

            stripped_cmd_part for raw_cmd_part in cmd_parts

            if raw_cmd_part and (stripped_cmd_part := raw_cmd_part.strip())

        )

        return ''.join((env_string, cleaned_up_cmd))



    def append_command(self, cmd, cmd_to_append):

        



        if self._SHELL_AND:

            cmd += ' %s %s' % (self._SHELL_AND, cmd_to_append)



        return cmd



    def wrap_for_exec(self, cmd):

        

        return cmd



    def quote(self, cmd):

        

        return shlex.quote(cmd)



    def join(self, cmd_parts):

        

        return shlex.join(cmd_parts)

