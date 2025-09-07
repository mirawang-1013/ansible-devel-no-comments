



from __future__ import annotations



import abc

import collections.abc as c

import contextlib

import dataclasses

import enum

import os

import re

import typing as t



                                                                                  

 

                                                                        

 

                                                                                                      

                                                                                                                             



PAIR_DELIMITER = ','

ASSIGNMENT_DELIMITER = '='

PATH_DELIMITER = '/'





                                                                                               

                                                     

@dataclasses.dataclass

class Completion(Exception):

    





@dataclasses.dataclass

class CompletionUnavailable(Completion):

    



    message: str = 'No completions available.'





@dataclasses.dataclass

class CompletionError(Completion):

    



    message: t.Optional[str] = None





@dataclasses.dataclass

class CompletionSuccess(Completion):

    



    list_mode: bool

    consumed: str

    continuation: str

    matches: list[str] = dataclasses.field(default_factory=list)



    @property

    def preserve(self) -> bool:

        

        return len(self.matches) > 1 and self.list_mode



    @property

    def completions(self) -> list[str]:

        

        completions = self.matches

        continuation = '' if self.list_mode else self.continuation



        if not self.preserve:

                                                                                           

            completions = [f'{self.consumed}{completion}{continuation}' for completion in completions]



        return completions





class ParserMode(enum.Enum):

    



    PARSE = enum.auto()

    COMPLETE = enum.auto()

    LIST = enum.auto()





class ParserError(Exception):

    





@dataclasses.dataclass

class ParserBoundary:

    



    delimiters: str

    required: bool

    match: t.Optional[str] = None

    ready: bool = True





@dataclasses.dataclass

class ParserState:

    



    mode: ParserMode

    remainder: str = ''

    consumed: str = ''

    boundaries: list[ParserBoundary] = dataclasses.field(default_factory=list)

    namespaces: list[t.Any] = dataclasses.field(default_factory=list)

    parts: list[str] = dataclasses.field(default_factory=list)



    @property

    def incomplete(self) -> bool:

        

        return self.remainder is not None



    def match(self, value: str, choices: list[str]) -> bool:

        

        if self.current_boundary:

            delimiters, delimiter = self.current_boundary.delimiters, self.current_boundary.match

        else:

            delimiters, delimiter = '', None



        for choice in choices:

            if choice.rstrip(delimiters) == choice:

                                         

                if value == choice:

                    return True                 

            else:

                                     

                if f'{value}{delimiter}' == choice:

                    return True                               



        return False



    def read(self) -> str:

        

        delimiters = "".join(boundary.delimiters for boundary in self.boundaries)



        if delimiters:

            pattern = '([' + re.escape(delimiters) + '])'

            regex = re.compile(pattern)

            parts = regex.split(self.remainder, 1)

        else:

            parts = [self.remainder]



        if len(parts) > 1:

            value, delimiter, remainder = parts

        else:

            value, delimiter, remainder = parts[0], None, None



        for boundary in reversed(self.boundaries):

            if delimiter and delimiter in boundary.delimiters:

                boundary.match = delimiter

                self.consumed += value + delimiter

                break



            boundary.match = None

            boundary.ready = False



            if boundary.required:

                break



        self.remainder = remainder



        return value



    @property

    def root_namespace(self) -> t.Any:

        

        return self.namespaces[0]



    @property

    def current_namespace(self) -> t.Any:

        

        return self.namespaces[-1]



    @property

    def current_boundary(self) -> t.Optional[ParserBoundary]:

        

        return self.boundaries[-1] if self.boundaries else None



    def set_namespace(self, namespace: t.Any) -> None:

        

        self.namespaces.append(namespace)



    @contextlib.contextmanager

    def delimit(self, delimiters: str, required: bool = True) -> c.Iterator[ParserBoundary]:

        

        boundary = ParserBoundary(delimiters=delimiters, required=required)



        self.boundaries.append(boundary)



        try:

            yield boundary

        finally:

            self.boundaries.pop()



        if boundary.required and not boundary.match:

            raise ParserError('required delimiter not found, hit up-level delimiter or end of input instead')





@dataclasses.dataclass

class DocumentationState:

    



    sections: dict[str, str] = dataclasses.field(default_factory=dict)





class Parser(metaclass=abc.ABCMeta):

    



    @abc.abstractmethod

    def parse(self, state: ParserState) -> t.Any:

        



    def document(self, state: DocumentationState) -> t.Optional[str]:

        

        raise Exception(f'Undocumented parser: {type(self)}')





class MatchConditions(enum.Flag):

    



    CHOICE = enum.auto()

    """Match any choice."""

    ANY = enum.auto()

    """Match any non-empty string."""

    NOTHING = enum.auto()

    """Match an empty string which is not followed by a boundary match."""





class DynamicChoicesParser(Parser, metaclass=abc.ABCMeta):

    



    def __init__(self, conditions: MatchConditions = MatchConditions.CHOICE) -> None:

        self.conditions = conditions



    @abc.abstractmethod

    def get_choices(self, value: str) -> list[str]:

        



    def no_completion_match(self, value: str) -> CompletionUnavailable:                                   

        

        return CompletionUnavailable()



    def no_choices_available(self, value: str) -> ParserError:                                   

        

        return ParserError('No choices available.')



    def parse(self, state: ParserState) -> t.Any:

        

        value = state.read()

        choices = self.get_choices(value)



        if state.mode == ParserMode.PARSE or state.incomplete:

            if self.conditions & MatchConditions.CHOICE and state.match(value, choices):

                return value



            if self.conditions & MatchConditions.ANY and value:

                return value



            if self.conditions & MatchConditions.NOTHING and not value and state.current_boundary and not state.current_boundary.match:

                return value



            if state.mode == ParserMode.PARSE:

                if choices:

                    raise ParserError(f'"{value}" not in: {", ".join(choices)}')



                raise self.no_choices_available(value)



            raise CompletionUnavailable()



        matches = [choice for choice in choices if choice.startswith(value)]



        if not matches:

            raise self.no_completion_match(value)



        continuation = state.current_boundary.delimiters if state.current_boundary and state.current_boundary.required else ''



        raise CompletionSuccess(

            list_mode=state.mode == ParserMode.LIST,

            consumed=state.consumed,

            continuation=continuation,

            matches=matches,

        )





class ChoicesParser(DynamicChoicesParser):

    



    def __init__(self, choices: list[str], conditions: MatchConditions = MatchConditions.CHOICE) -> None:

        self.choices = choices



        super().__init__(conditions=conditions)



    def get_choices(self, value: str) -> list[str]:

        

        return self.choices



    def document(self, state: DocumentationState) -> t.Optional[str]:

        

        return '|'.join(self.choices)





class EnumValueChoicesParser(ChoicesParser):

    



    def __init__(self, enum_type: t.Type[enum.Enum], conditions: MatchConditions = MatchConditions.CHOICE) -> None:

        self.enum_type = enum_type



        super().__init__(choices=[str(item.value) for item in enum_type], conditions=conditions)



    def parse(self, state: ParserState) -> t.Any:

        

        value = super().parse(state)

        return self.enum_type(value)





class IntegerParser(DynamicChoicesParser):

    



    PATTERN = re.compile('^[1-9][0-9]*$')



    def __init__(self, maximum: t.Optional[int] = None) -> None:

        self.maximum = maximum



        super().__init__()



    def get_choices(self, value: str) -> list[str]:

        

        if not value:

            numbers = list(range(1, 10))

        elif self.PATTERN.search(value):

            int_prefix = int(value)

            base = int_prefix * 10

            numbers = [int_prefix] + [base + i for i in range(0, 10)]

        else:

            numbers = []



                                                   



        if self.maximum is not None:

            numbers = [n for n in numbers if n <= self.maximum]



        return [str(n) for n in numbers]



    def parse(self, state: ParserState) -> t.Any:

        

        value = super().parse(state)

        return int(value)



    def document(self, state: DocumentationState) -> t.Optional[str]:

        

        return '{integer}'





class BooleanParser(ChoicesParser):

    



    def __init__(self) -> None:

        super().__init__(['yes', 'no'])



    def parse(self, state: ParserState) -> bool:

        

        value = super().parse(state)

        return value == 'yes'





class AnyParser(ChoicesParser):

    



    def __init__(self, nothing: bool = False, no_match_message: t.Optional[str] = None) -> None:

        self.no_match_message = no_match_message



        conditions = MatchConditions.ANY



        if nothing:

            conditions |= MatchConditions.NOTHING



        super().__init__([], conditions=conditions)



    def no_completion_match(self, value: str) -> CompletionUnavailable:

        

        if self.no_match_message:

            return CompletionUnavailable(message=self.no_match_message)



        return super().no_completion_match(value)



    def no_choices_available(self, value: str) -> ParserError:

        

        if self.no_match_message:

            return ParserError(self.no_match_message)



        return super().no_choices_available(value)





class RelativePathNameParser(DynamicChoicesParser):

    



    RELATIVE_NAMES = ['.', '..']



    def __init__(self, choices: list[str]) -> None:

        self.choices = choices



        super().__init__()



    def get_choices(self, value: str) -> list[str]:

        

        choices = list(self.choices)



        if value in self.RELATIVE_NAMES:

                                                                                                    

                                                                                                               

            choices.extend(f'{item}{PATH_DELIMITER}' for item in self.RELATIVE_NAMES)



        return choices





class FileParser(Parser):

    



    def parse(self, state: ParserState) -> str:

        

        if state.mode == ParserMode.PARSE:

            path = AnyParser().parse(state)



            if not os.path.isfile(path):

                raise ParserError(f'Not a file: {path}')

        else:

            path = ''



            with state.delimit(PATH_DELIMITER, required=False) as boundary:                        

                while boundary.ready:

                    directory = path or '.'



                    try:

                        with os.scandir(directory) as scan:                                 

                            choices = [f'{item.name}{PATH_DELIMITER}' if item.is_dir() else item.name for item in scan]

                    except OSError:

                        choices = []



                    if not path:

                        choices.append(PATH_DELIMITER)                        

                        choices.append('../')                          



                    part = RelativePathNameParser(choices).parse(state)

                    path += f'{part}{boundary.match or ""}'



        return path





class AbsolutePathParser(Parser):

    



    def parse(self, state: ParserState) -> t.Any:

        

        path = ''



        with state.delimit(PATH_DELIMITER, required=False) as boundary:                        

            while boundary.ready:

                if path:

                    path += AnyParser(nothing=True).parse(state)

                else:

                    path += ChoicesParser([PATH_DELIMITER]).parse(state)



                path += boundary.match or ''



        return path





class NamespaceParser(Parser, metaclass=abc.ABCMeta):

    



    def parse(self, state: ParserState) -> t.Any:

        

        namespace = state.current_namespace

        current = getattr(namespace, self.dest)



        if current and self.limit_one:

            if state.mode == ParserMode.PARSE:

                raise ParserError('Option cannot be specified more than once.')



            raise CompletionError('Option cannot be specified more than once.')



        value = self.get_value(state)



        if self.use_list:

            if not current:

                current = []

                setattr(namespace, self.dest, current)



            current.append(value)

        else:

            setattr(namespace, self.dest, value)



        return value



    def get_value(self, state: ParserState) -> t.Any:

        

        return super().parse(state)



    @property

    def use_list(self) -> bool:

        

        return False



    @property

    def limit_one(self) -> bool:

        

        return not self.use_list



    @property

    @abc.abstractmethod

    def dest(self) -> str:

        





class NamespaceWrappedParser(NamespaceParser):

    



    def __init__(self, dest: str, parser: Parser) -> None:

        self._dest = dest

        self.parser = parser



    def get_value(self, state: ParserState) -> t.Any:

        

        return self.parser.parse(state)



    @property

    def dest(self) -> str:

        

        return self._dest





class KeyValueParser(Parser, metaclass=abc.ABCMeta):

    



    @abc.abstractmethod

    def get_parsers(self, state: ParserState) -> dict[str, Parser]:

        



    def parse(self, state: ParserState) -> t.Any:

        

        namespace = state.current_namespace

        parsers = self.get_parsers(state)

        keys = list(parsers)



        with state.delimit(PAIR_DELIMITER, required=False) as pair:                        

            while pair.ready:

                with state.delimit(ASSIGNMENT_DELIMITER):

                    key = ChoicesParser(keys).parse(state)



                value = parsers[key].parse(state)



                setattr(namespace, key, value)



                keys.remove(key)



        return namespace





class PairParser(Parser, metaclass=abc.ABCMeta):

    



    def parse(self, state: ParserState) -> t.Any:

        

        namespace = self.create_namespace()



        state.set_namespace(namespace)



        with state.delimit(self.delimiter, self.required) as boundary:                        

            choice = self.get_left_parser(state).parse(state)



        if boundary.match:

            self.get_right_parser(choice).parse(state)



        return namespace



    @property

    def required(self) -> bool:

        

        return False



    @property

    def delimiter(self) -> str:

        

        return PAIR_DELIMITER



    @abc.abstractmethod

    def create_namespace(self) -> t.Any:

        



    @abc.abstractmethod

    def get_left_parser(self, state: ParserState) -> Parser:

        



    @abc.abstractmethod

    def get_right_parser(self, choice: t.Any) -> Parser:

        





class TypeParser(Parser, metaclass=abc.ABCMeta):

    



    def get_parsers(self, state: ParserState) -> dict[str, Parser]:                                   

        

        return self.get_stateless_parsers()



    @abc.abstractmethod

    def get_stateless_parsers(self) -> dict[str, Parser]:

        



    def parse(self, state: ParserState) -> t.Any:

        

        parsers = self.get_parsers(state)



        with state.delimit(':'):

            key = ChoicesParser(list(parsers)).parse(state)



        value = parsers[key].parse(state)



        return value

