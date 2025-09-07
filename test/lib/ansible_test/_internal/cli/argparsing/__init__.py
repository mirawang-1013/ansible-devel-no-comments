



from __future__ import annotations



import abc

import argparse

import os

import re

import typing as t



from .argcompletion import (

    OptionCompletionFinder,

    get_comp_type,

    register_safe_action,

    warn,

)



from .parsers import (

    Completion,

    CompletionError,

    CompletionSuccess,

    CompletionUnavailable,

    DocumentationState,

    NamespaceParser,

    Parser,

    ParserError,

    ParserMode,

    ParserState,

)





class RegisteredCompletionFinder(OptionCompletionFinder):

    



    def __init__(self, *args, **kwargs) -> None:

        super().__init__(*args, **kwargs)



        self.registered_completions: t.Optional[list[str]] = None



    def completer(

        self,

        prefix: str,

        action: argparse.Action,

        parsed_args: argparse.Namespace,

        **kwargs,

    ) -> list[str]:

        

        kwargs.clear()

        del kwargs



        completions = self.get_completions(prefix, action, parsed_args)



        if action.nargs and not isinstance(action.nargs, int):

                                                                                              

            self.registered_completions = completions



        return completions



    @abc.abstractmethod

    def get_completions(

        self,

        prefix: str,

        action: argparse.Action,

        parsed_args: argparse.Namespace,

    ) -> list[str]:

        



    def quote_completions(self, completions, cword_prequote, last_wordbreak_pos):

        

        if self.registered_completions is not None:

                                                                                                                        

                                                                                                                    

            allowed_completions = set(self.registered_completions)

            completions = [completion for completion in completions if completion in allowed_completions]



        return super().quote_completions(completions, cword_prequote, last_wordbreak_pos)





class CompositeAction(argparse.Action, metaclass=abc.ABCMeta):

    



    documentation_state: dict[t.Type[CompositeAction], DocumentationState] = {}



    def __init__(

        self,

        *args,

        **kwargs,

    ):

        self.definition = self.create_parser()

        self.documentation_state[type(self)] = documentation_state = DocumentationState()

        self.definition.document(documentation_state)



        kwargs.update(dest=self.definition.dest)



        super().__init__(*args, **kwargs)



        register_safe_action(type(self))



    @abc.abstractmethod

    def create_parser(self) -> NamespaceParser:

        



    def __call__(

        self,

        parser,

        namespace,

        values,

        option_string=None,

    ):

        state = ParserState(mode=ParserMode.PARSE, namespaces=[namespace], remainder=values)



        try:

            self.definition.parse(state)

        except ParserError as ex:

            error = str(ex)

        except CompletionError as ex:

            error = ex.message

        else:

            return



        if get_comp_type():

                                                                                                                                

            return                                                                                 



        raise argparse.ArgumentError(self, error)





class CompositeActionCompletionFinder(RegisteredCompletionFinder):

    



    def get_completions(

        self,

        prefix: str,

        action: argparse.Action,

        parsed_args: argparse.Namespace,

    ) -> list[str]:

        

        assert isinstance(action, CompositeAction)



        state = ParserState(

            mode=ParserMode.LIST if self.list_mode else ParserMode.COMPLETE,

            remainder=prefix,

            namespaces=[parsed_args],

        )



        answer = complete(action.definition, state)



        completions = []



        if isinstance(answer, CompletionSuccess):

            self.disable_completion_mangling = answer.preserve

            completions = answer.completions



        if isinstance(answer, CompletionError):

            warn(answer.message)



        return completions





def detect_file_listing(value: str, mode: ParserMode) -> bool:

    

    listing = False



    if mode == ParserMode.LIST:

        right = re.split('[=:]', value)[-1]

        listing = not right or os.path.exists(right)



        if not listing:

            directory = os.path.dirname(right)



                                           

            try:

                filenames = os.listdir(directory or '.')

            except Exception:                                

                pass

            else:

                listing = any(filename.startswith(right) for filename in filenames)



    return listing





def detect_false_file_completion(value: str, mode: ParserMode) -> bool:

    

    completion = False



    if mode == ParserMode.COMPLETE:

        completion = True



        right = re.split('[=:]', value)[-1]

        directory, prefix = os.path.split(right)



                                       

        try:

            filenames = os.listdir(directory or '.')

        except Exception:                                

            pass

        else:

            matches = [filename for filename in filenames if filename.startswith(prefix)]

            completion = len(matches) == 1



    return completion





def complete(

    completer: Parser,

    state: ParserState,

) -> Completion:

    

    value = state.remainder



    answer: Completion



    try:

        completer.parse(state)

        raise ParserError('completion expected')

    except CompletionUnavailable as ex:

        if detect_file_listing(value, state.mode):

                                                                                                                                      

                                                                                                                                                      

            answer = CompletionError(ex.message)

        elif detect_false_file_completion(value, state.mode):

                                                                                                                                              

                                                                                                                                          

            answer = CompletionSuccess(

                list_mode=True,                                                                 

                consumed='',

                continuation='',

                matches=['completion', 'invalid'],

            )

        else:

            answer = ex

    except Completion as ex:

        answer = ex



    return answer

