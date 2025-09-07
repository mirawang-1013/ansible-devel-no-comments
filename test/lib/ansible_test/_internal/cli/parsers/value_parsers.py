



from __future__ import annotations



import collections.abc as c

import typing as t



from ...host_configs import (

    NativePythonConfig,

    PythonConfig,

    VirtualPythonConfig,

)



from ..argparsing.parsers import (

    AbsolutePathParser,

    AnyParser,

    ChoicesParser,

    DocumentationState,

    IntegerParser,

    MatchConditions,

    Parser,

    ParserError,

    ParserState,

    ParserBoundary,

)





class PythonParser(Parser):

    



    def __init__(

        self,

        versions: c.Sequence[str],

        *,

        allow_default: bool,

        allow_venv: bool,

    ):

        version_choices = list(versions)



        if allow_default:

            version_choices.append('default')



        first_choices = list(version_choices)



        if allow_venv:

            first_choices.append('venv/')



        venv_choices = list(version_choices) + ['system-site-packages/']



        self.versions = versions

        self.allow_default = allow_default

        self.allow_venv = allow_venv

        self.version_choices = version_choices

        self.first_choices = first_choices

        self.venv_choices = venv_choices

        self.venv_choices = venv_choices



    def parse(self, state: ParserState) -> t.Any:

        

        boundary: ParserBoundary



        with state.delimit('@/', required=False) as boundary:

            version = ChoicesParser(self.first_choices).parse(state)



        python: PythonConfig



        if version == 'venv':

            with state.delimit('@/', required=False) as boundary:

                version = ChoicesParser(self.venv_choices).parse(state)



            if version == 'system-site-packages':

                system_site_packages = True



                with state.delimit('@', required=False) as boundary:

                    version = ChoicesParser(self.version_choices).parse(state)

            else:

                system_site_packages = False



            python = VirtualPythonConfig(version=version, system_site_packages=system_site_packages)

        else:

            python = NativePythonConfig(version=version)



        if boundary.match == '@':

                                                                                                                                                      

            python.path = AbsolutePathParser().parse(state)



        return python



    def document(self, state: DocumentationState) -> t.Optional[str]:

        



        docs = '[venv/[system-site-packages/]]' if self.allow_venv else ''



        if self.versions:

            docs += '|'.join(self.version_choices)

        else:

            docs += '{X.Y}'



        docs += '[@{path|dir/}]'



        return docs





class PlatformParser(ChoicesParser):

    



    def __init__(self, choices: list[str]) -> None:

        super().__init__(choices, conditions=MatchConditions.CHOICE | MatchConditions.ANY)



    def parse(self, state: ParserState) -> t.Any:

        

        value = super().parse(state)



        if len(value.split('/')) != 2:

            raise ParserError(f'invalid platform format: {value}')



        return value





class SshConnectionParser(Parser):

    



    EXPECTED_FORMAT = '{user}@{host}[:{port}]'



    def parse(self, state: ParserState) -> t.Any:

        

        namespace = state.current_namespace



        with state.delimit('@'):

            user = AnyParser(no_match_message=f'Expected { user}  from: {self.EXPECTED_FORMAT}').parse(state)



        setattr(namespace, 'user', user)



        with state.delimit(':', required=False) as colon:                        

            host = AnyParser(no_match_message=f'Expected { host}  from: {self.EXPECTED_FORMAT}').parse(state)



        setattr(namespace, 'host', host)



        if colon.match:

            port = IntegerParser(65535).parse(state)

            setattr(namespace, 'port', port)



        return namespace



    def document(self, state: DocumentationState) -> t.Optional[str]:

        

        return self.EXPECTED_FORMAT

