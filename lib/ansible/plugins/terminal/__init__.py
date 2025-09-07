 

                       

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

 

from __future__ import annotations



import re



from abc import ABC, abstractmethod



from ansible.errors import AnsibleConnectionFailure





class TerminalBase(ABC):

    



                                                   

    terminal_stdout_re = []                          



                                                   

    terminal_stderr_re = []                          



                                                              

    ansi_re = [

        re.compile(br'\x1b\[\?1h\x1b='),                   

        re.compile(br'\x08.'),                           

        re.compile(br"\x1b\[m"),                           

    ]



                              

    terminal_initial_prompt = None



                              

    terminal_initial_answer = None



                                      

    terminal_inital_prompt_newline = True



    def __init__(self, connection):

        self._connection = connection



    def _exec_cli_command(self, cmd, check_rc=True):

        

        return self._connection.exec_command(cmd)



    def _get_prompt(self):

        

        return self._connection.get_prompt()



    def on_open_shell(self):

        

        pass



    def on_close_shell(self):

        

        pass



    def on_become(self, passwd=None):

        

        pass



    def on_unbecome(self):

        

        pass



    def on_authorize(self, passwd=None):

        

        return self.on_become(passwd)



    def on_deauthorize(self):

        

        return self.on_unbecome()

