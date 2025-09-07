



from __future__ import annotations



from .argparsing import (

    CompositeAction,

    NamespaceParser,

)



from .parsers import (

    DelegatedControllerParser,

    NetworkSshTargetParser,

    NetworkTargetParser,

    OriginControllerParser,

    PosixSshTargetParser,

    PosixTargetParser,

    SanityPythonTargetParser,

    UnitsPythonTargetParser,

    WindowsSshTargetParser,

    WindowsTargetParser,

)





class OriginControllerAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return OriginControllerParser()





class DelegatedControllerAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return DelegatedControllerParser()





class PosixTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return PosixTargetParser()





class WindowsTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return WindowsTargetParser()





class NetworkTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return NetworkTargetParser()





class SanityPythonTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return SanityPythonTargetParser()





class UnitsPythonTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return UnitsPythonTargetParser()





class PosixSshTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return PosixSshTargetParser()





class WindowsSshTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return WindowsSshTargetParser()





class NetworkSshTargetAction(CompositeAction):

    



    def create_parser(self) -> NamespaceParser:

        

        return NetworkSshTargetParser()

