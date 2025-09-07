                       

                                    

                                                                                                          



from __future__ import annotations as _annotations



import warnings as _warnings



from ansible.module_utils.common.warnings import deprecate as _deprecate



_PARAMIKO_IMPORT_ERR = None



try:

    with _warnings.catch_warnings():

                                                                                                           

                                                             

        _warnings.filterwarnings('ignore', message='Blowfish has been ', category=UserWarning)

                                                                                                                      

                                                             

        _warnings.filterwarnings('ignore', message='TripleDES has been ', category=UserWarning)

        import paramiko as _paramiko

                                                                               

                                                              

                                                     

except Exception as err:

    _paramiko = None                          

    _PARAMIKO_IMPORT_ERR = err





def __getattr__(name: str) -> object:

    

    if (res := globals().get(f'_{name}', ...)) is not ...:

        _deprecate(f'The {name!r} compat import is deprecated.', version='2.21')



        return res



    raise AttributeError(name)

