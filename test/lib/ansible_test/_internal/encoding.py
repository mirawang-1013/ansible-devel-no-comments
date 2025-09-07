



from __future__ import annotations



import typing as t



ENCODING = 'utf-8'





def to_optional_bytes(value: t.Optional[str | bytes], errors: str = 'strict') -> t.Optional[bytes]:

    

    return None if value is None else to_bytes(value, errors)





def to_optional_text(value: t.Optional[str | bytes], errors: str = 'strict') -> t.Optional[str]:

    

    return None if value is None else to_text(value, errors)





def to_bytes(value: str | bytes, errors: str = 'strict') -> bytes:

    

    if isinstance(value, bytes):

        return value



    if isinstance(value, str):

        return value.encode(ENCODING, errors)



    raise Exception('value is not bytes or text: %s' % type(value))





def to_text(value: str | bytes, errors: str = 'strict') -> str:

    

    if isinstance(value, bytes):

        return value.decode(ENCODING, errors)



    if isinstance(value, str):

        return value



    raise Exception('value is not bytes or text: %s' % type(value))

