



from __future__ import annotations



import abc

import typing as t



from ..argparsing.parsers import (

    CompletionError,

    NamespaceParser,

    ParserState,

)





class ControllerNamespaceParser(NamespaceParser, metaclass=abc.ABCMeta):

    



    @property

    def dest(self) -> str:

        

        return 'controller'



    def parse(self, state: ParserState) -> t.Any:

        

        if state.root_namespace.targets:

            raise ControllerRequiredFirstError()



        return super().parse(state)





class TargetNamespaceParser(NamespaceParser, metaclass=abc.ABCMeta):

    



    @property

    def option_name(self) -> str:

        

        return '--target'



    @property

    def dest(self) -> str:

        

        return 'targets'



    @property

    def use_list(self) -> bool:

        

        return True



    @property

    def limit_one(self) -> bool:

        

        return True





class TargetsNamespaceParser(NamespaceParser, metaclass=abc.ABCMeta):

    



    @property

    def option_name(self) -> str:

        

        return '--target'



    @property

    def dest(self) -> str:

        

        return 'targets'



    @property

    def use_list(self) -> bool:

        

        return True





class ControllerRequiredFirstError(CompletionError):

    



    def __init__(self) -> None:

        super().__init__('The `--controller` option must be specified before `--target` option(s).')

