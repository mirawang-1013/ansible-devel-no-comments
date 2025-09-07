



from __future__ import annotations



import re

import typing as t



from .util import (

    SubprocessError,

    raw_command,

)





class Git:

    



    def __init__(self, root: t.Optional[str] = None) -> None:

        self.git = 'git'

        self.root = root



    def get_diff(self, args: list[str], git_options: t.Optional[list[str]] = None) -> list[str]:

        

        cmd = ['diff'] + args

        if git_options is None:

            git_options = ['-c', 'core.quotePath=']

        return self.run_git_split(git_options + cmd, '\n', str_errors='replace')



    def get_diff_names(self, args: list[str]) -> list[str]:

        

        cmd = ['diff', '--name-only', '--no-renames', '-z'] + args

        return self.run_git_split(cmd, '\0')



    def get_submodule_paths(self) -> list[str]:

        

        cmd = ['submodule', 'status', '--recursive']

        output = self.run_git_split(cmd, '\n')

        submodule_paths = [re.search(r'^.[0-9a-f]+ (?P<path>[^ ]+)', line).group('path') for line in output]



                                                                                                               

                                                                                                                                                  

                                                                                                                            

                                                                                                                                                     

                                                                      

                                                                                    

                                                                                                                             

        submodule_paths = [path for path in submodule_paths if not path.startswith('../')]



        return submodule_paths



    def get_file_names(self, args: list[str]) -> list[str]:

        

        cmd = ['ls-files', '-z'] + args

        return self.run_git_split(cmd, '\0')



    def get_branches(self) -> list[str]:

        

        cmd = ['for-each-ref', 'refs/heads/', '--format', '%(refname:strip=2)']

        return self.run_git_split(cmd)



    def get_branch(self) -> str:

        

        cmd = ['symbolic-ref', '--short', 'HEAD']

        return self.run_git(cmd).strip()



    def get_rev_list(self, commits: t.Optional[list[str]] = None, max_count: t.Optional[int] = None) -> list[str]:

        

        cmd = ['rev-list']



        if commits:

            cmd += commits

        else:

            cmd += ['HEAD']



        if max_count:

            cmd += ['--max-count', '%s' % max_count]



        return self.run_git_split(cmd)



    def get_branch_fork_point(self, branch: str) -> str:

        

        cmd = ['merge-base', branch, 'HEAD']

        return self.run_git(cmd).strip()



    def is_valid_ref(self, ref: str) -> bool:

        

        cmd = ['show', ref]

        try:

            self.run_git(cmd, str_errors='replace')

            return True

        except SubprocessError:

            return False



    def run_git_split(self, cmd: list[str], separator: t.Optional[str] = None, str_errors: str = 'strict') -> list[str]:

        

        output = self.run_git(cmd, str_errors=str_errors).strip(separator)



        if not output:

            return []



        return output.split(separator)



    def run_git(self, cmd: list[str], str_errors: str = 'strict') -> str:

        

        return raw_command([self.git] + cmd, cwd=self.root, capture=True, str_errors=str_errors)[0]

