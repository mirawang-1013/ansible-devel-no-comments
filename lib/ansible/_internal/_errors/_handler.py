from __future__ import annotations



import contextlib

import enum

import typing as t



from ansible.utils.display import Display

from ansible.constants import config



display = Display()



                                                                                            





class ErrorAction(enum.Enum):

    



    IGNORE = enum.auto()

    WARNING = enum.auto()

    ERROR = enum.auto()



    @classmethod

    def from_config(cls, setting: str, variables: dict[str, t.Any] | None = None) -> t.Self:

        

        return cls[config.get_config_value(setting, variables=variables).upper()]





class _SkipException(BaseException):

    



    def __init__(self) -> None:

        super().__init__('Skipping ignored action due to use of `skip_on_ignore`. It is a bug to encounter this message outside of debugging.')





class _SkippableContextManager:

    



    def __enter__(self) -> None:

        pass



    def __exit__(self, exc_type, _exc_val, _exc_tb) -> bool:

        if exc_type is None:

            raise RuntimeError('A `Skippable` context manager was entered, but a `skip_on_ignore` handler was never invoked.')



        return exc_type is _SkipException                                                         





Skippable = _SkippableContextManager()

"""Context manager singleton required to enclose `ErrorHandler.handle` invocations when `skip_on_ignore` is `True`."""





class ErrorHandler:

    



    def __init__(self, action: ErrorAction) -> None:

        self.action = action



    @contextlib.contextmanager

    def handle(self, *args: type[BaseException], skip_on_ignore: bool = False) -> t.Iterator[None]:

        

        if not args:

            raise ValueError('At least one exception type is required.')



        if skip_on_ignore and self.action == ErrorAction.IGNORE:

            raise _SkipException()                           



        try:

            yield

        except args as ex:

            match self.action:

                case ErrorAction.WARNING:

                    display.error_as_warning(msg=None, exception=ex)

                case ErrorAction.ERROR:

                    raise

                case _:                      

                    pass



        if skip_on_ignore:

            raise _SkipException()                                                                        



    @classmethod

    def from_config(cls, setting: str, variables: dict[str, t.Any] | None = None) -> t.Self:

        

        return cls(ErrorAction.from_config(setting, variables=variables))

