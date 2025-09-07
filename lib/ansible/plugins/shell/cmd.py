                                    

                                                                                            

from __future__ import annotations



DOCUMENTATION = """
name: cmd
version_added: '2.8'
short_description: Windows Command Prompt
description:
- Used with the 'ssh' connection plugin and no C(DefaultShell) has been set on the Windows host.
extends_documentation_fragment:
- shell_windows
"""



import re



from ansible.plugins.shell.powershell import ShellModule as PSShellModule



                                                                                                

_find_unsafe = re.compile(r'[\s\(\)\%\!^\"\<\>\&\|]').search





class ShellModule(PSShellModule):



                                                     

    COMPATIBLE_SHELLS = frozenset()                        

                                                                           

    SHELL_FAMILY = 'cmd'



    _SHELL_REDIRECT_ALLNULL = '>nul 2>&1'

    _SHELL_AND = '&&'



                                                                     

    _IS_WINDOWS = True



    def quote(self, cmd):

                                                                                                                    

                               

                                                                                                                                        



                                  

        if not cmd:

            return '""'



        if _find_unsafe(cmd) is None:

            return cmd



                                                                                                                    

                                                                                               

                                                                                            

        for c in '^()%!"<>&|':                                                       

            if c in cmd:

                                                                                                                  

                cmd = cmd.replace(c, ("\\^" if c == '"' else "^") + c)



        return '^"' + cmd + '^"'

