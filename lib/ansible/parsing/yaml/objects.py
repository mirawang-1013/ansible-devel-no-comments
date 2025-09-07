



from __future__ import annotations as _annotations



import typing as _t



from ansible.module_utils._internal import _datatag

from ansible.module_utils.common.text import converters as _converters

from ansible.parsing import vault as _vault



_UNSET = _t.cast(_t.Any, object())





class _AnsibleMapping(dict):

    



    def __new__(cls, value=_UNSET, /, **kwargs):

        if value is _UNSET:

            return dict(**kwargs)



        return _datatag.AnsibleTagHelper.tag_copy(value, dict(value, **kwargs))





class _AnsibleUnicode(str):

    



    def __new__(cls, object=_UNSET, **kwargs):

        if object is _UNSET:

            return str(**kwargs)



        return _datatag.AnsibleTagHelper.tag_copy(object, str(object, **kwargs))





class _AnsibleSequence(list):

    



    def __new__(cls, value=_UNSET, /):

        if value is _UNSET:

            return list()



        return _datatag.AnsibleTagHelper.tag_copy(value, list(value))





class _AnsibleVaultEncryptedUnicode:

    



    def __new__(cls, ciphertext: str | bytes):

        encrypted_string = _vault.EncryptedString(ciphertext=_converters.to_text(_datatag.AnsibleTagHelper.untag(ciphertext)))



        return _datatag.AnsibleTagHelper.tag_copy(ciphertext, encrypted_string)





def __getattr__(name: str) -> _t.Any:

    

    if (value := globals().get(f'_{name}', None)) and name.startswith('Ansible'):

                                                                                                        

                                                   

         

                               

                                                       

                                                                                                

                             

           



        return value



    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')

