from __future__ import annotations



from ansible.module_utils._internal._json import _profiles

from ansible.module_utils._internal._json._profiles import _tagless





class LegacyTargetJSONEncoder(_tagless.Encoder):

    



    def __init__(self, preprocess_unsafe: bool = False, vault_to_text: bool = False, _decode_bytes: bool = False, **kwargs) -> None:

        self._decode_bytes = _decode_bytes



                                                                                                              

                                                                                                                          



        super().__init__(**kwargs)



    def default(self, o: object) -> object:

        if self._decode_bytes:

            if type(o) is _profiles._WrappedValue:                                         

                o = o.wrapped



            if isinstance(o, bytes):

                return o.decode(errors='surrogateescape')                                                                    



        return super().default(o)

