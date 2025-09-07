



from __future__ import annotations



import contextlib

import typing as t





class _Checker:

    @staticmethod

    def check(value: object, msg: str | None = 'Value is not truthy.') -> None:

        

        if not value:

            raise AssertionError(msg)





@contextlib.contextmanager

def hard_fail_context(msg: str) -> t.Generator[_Checker]:

    

    try:

        yield _Checker()

    except BaseException as ex:

        raise BaseException(f"Hard failure: {msg}") from ex

