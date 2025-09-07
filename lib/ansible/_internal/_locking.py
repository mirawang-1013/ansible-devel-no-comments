from __future__ import annotations



import contextlib

import fcntl

import typing as t





@contextlib.contextmanager

def named_mutex(path: str) -> t.Iterator[None]:

    

    with open(path, 'a') as file:

        fcntl.flock(file, fcntl.LOCK_EX)



        try:

            yield

        finally:

            fcntl.flock(file, fcntl.LOCK_UN)

