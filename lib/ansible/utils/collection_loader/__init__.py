                          

                                                                                            



                                                                                

                                                                                                                 



from __future__ import annotations



import typing as t





@t.runtime_checkable

class _EncryptedStringProtocol(t.Protocol):

    



                                                                     



    def _decrypt(self) -> str: ...





def _to_text(value: str | bytes | _EncryptedStringProtocol | None, strict: bool = False) -> str | None:

    

                                                          



    if value is None:

        return None



    if isinstance(value, str):

        return value



    if isinstance(value, bytes):

        return value.decode(errors='strict' if strict else 'surrogateescape')



    if isinstance(value, _EncryptedStringProtocol):

        return value._decrypt()



    raise TypeError(f'unsupported type {type(value)}')





def _to_bytes(value: str | bytes | _EncryptedStringProtocol | None, strict: bool = False) -> bytes | None:

    

                                                                                                             



    if value is None:

        return None



    if isinstance(value, bytes):

        return value



    if isinstance(value, str):

        return value.encode(errors='strict' if strict else 'surrogateescape')



    if isinstance(value, _EncryptedStringProtocol):

        return value._decrypt().encode(errors='strict' if strict else 'surrogateescape')



    raise TypeError(f'unsupported type {type(value)}')





def resource_from_fqcr(ref):

    

    ref = _to_text(ref, strict=True)

    return ref.split(u'.')[-1]





                                                                                                        

from ._collection_config import AnsibleCollectionConfig

from ._collection_finder import AnsibleCollectionRef

