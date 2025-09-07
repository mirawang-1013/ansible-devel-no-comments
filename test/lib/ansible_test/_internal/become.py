



from __future__ import annotations



import abc

import shlex



from .util import (

    get_subclasses,

)





class Become(metaclass=abc.ABCMeta):

    



    @classmethod

    def name(cls) -> str:

        

        return cls.__name__.lower()



    @property

    @abc.abstractmethod

    def method(self) -> str:

        



    @abc.abstractmethod

    def prepare_command(self, command: list[str]) -> list[str]:

        





class Doas(Become):

    



    @property

    def method(self) -> str:

        

        raise NotImplementedError('Ansible has no built-in doas become plugin.')



    def prepare_command(self, command: list[str]) -> list[str]:

        

        become = ['doas', '-n']



        if command:

            become.extend(['sh', '-c', shlex.join(command)])

        else:

            become.extend(['-s'])



        return become





class DoasSudo(Doas):

    



    @classmethod

    def name(cls) -> str:

        

        return 'doas_sudo'



    @property

    def method(self) -> str:

        

        return 'sudo'





class Su(Become):

    



    @property

    def method(self) -> str:

        

        return 'su'



    def prepare_command(self, command: list[str]) -> list[str]:

        

        become = ['su', '-l', 'root']



        if command:

            become.extend(['-c', shlex.join(command)])



        return become





class SuSudo(Su):

    



    @classmethod

    def name(cls) -> str:

        

        return 'su_sudo'



    @property

    def method(self) -> str:

        

        return 'sudo'





class Sudo(Become):

    



    @property

    def method(self) -> str:

        

        return 'sudo'



    def prepare_command(self, command: list[str]) -> list[str]:

        

        become = ['sudo', '-in']



        if command:

            become.extend(['sh', '-c', shlex.join(command)])



        return become





SUPPORTED_BECOME_METHODS = {cls.name(): cls for cls in get_subclasses(Become)}

