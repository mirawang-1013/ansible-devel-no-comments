                       

                                      

                                                                                            

"""Signature verification helpers."""

from __future__ import annotations



from ansible.errors import AnsibleError

from ansible.galaxy.user_agent import user_agent

from ansible.module_utils.urls import open_url



import contextlib

import inspect

import os

import subprocess

import typing as t



from dataclasses import dataclass, fields as dc_fields

from urllib.error import HTTPError, URLError



if t.TYPE_CHECKING:

    from ansible.utils.display import Display





def get_signature_from_source(source, display=None):                                           

    if display is not None:

        display.vvvv(f"Using signature at {source}")

    try:

        with open_url(

            source,

            http_agent=user_agent(),

            validate_certs=True,

            follow_redirects='safe'

        ) as resp:

            signature = resp.read()

    except (HTTPError, URLError) as e:

        raise AnsibleError(

            f"Failed to get signature for collection verification from '{source}': {e}"

        ) from e



    return signature





def run_gpg_verify(

    manifest_file,             

    signature,             

    keyring,             

    display,                 

):                                  

    status_fd_read, status_fd_write = os.pipe()



                                                                          

    remove_keybox = not os.path.exists(keyring)



    cmd = [

        'gpg',

        f'--status-fd={status_fd_write}',

        '--verify',

        '--batch',

        '--no-tty',

        '--no-default-keyring',

        f'--keyring={keyring}',

        '-',

        manifest_file,

    ]

    cmd_str = ' '.join(cmd)

    display.vvvv(f"Running command '{cmd}'")



    try:

        p = subprocess.Popen(

            cmd,

            stdin=subprocess.PIPE,

            stdout=subprocess.PIPE,

            stderr=subprocess.PIPE,

            pass_fds=(status_fd_write,),

            encoding='utf8',

        )

    except (FileNotFoundError, subprocess.SubprocessError) as err:

        raise AnsibleError(

            f"Failed during GnuPG verification with command '{cmd_str}': {err}"

        ) from err

    else:

        stdout, stderr = p.communicate(input=signature)

    finally:

        os.close(status_fd_write)



    if remove_keybox:

        with contextlib.suppress(OSError):

            os.remove(keyring)



    with os.fdopen(status_fd_read) as f:

        stdout = f.read()

        display.vvvv(

            f"stdout: \n{stdout}\nstderr: \n{stderr}\n(exit code {p.returncode})"

        )

        return stdout, p.returncode





def parse_gpg_errors(status_out):                                           

    for line in status_out.splitlines():

        if not line:

            continue

        try:

            _dummy, status, remainder = line.split(maxsplit=2)

        except ValueError:

            _dummy, status = line.split(maxsplit=1)

            remainder = None



        try:

            cls = GPG_ERROR_MAP[status]

        except KeyError:

            continue



        fields = [status]

        if remainder:

            fields.extend(

                remainder.split(

                    None,

                    len(dc_fields(cls)) - 2

                )

            )



        yield cls(*fields)





@dataclass(frozen=True, slots=True)

class GpgBaseError(Exception):

    status: str



    @classmethod

    def get_gpg_error_description(cls) -> str:

        

        return ' '.join(cls.__doc__.split())



    def __post_init__(self):

        for field_name, field_type in inspect.get_annotations(type(self), eval_str=True).items():

            super(GpgBaseError, self).__setattr__(field_name, field_type(getattr(self, field_name)))





@dataclass(frozen=True, slots=True)

class GpgExpSig(GpgBaseError):

    

    keyid: str

    username: str





@dataclass(frozen=True, slots=True)

class GpgExpKeySig(GpgBaseError):

    

    keyid: str

    username: str





@dataclass(frozen=True, slots=True)

class GpgRevKeySig(GpgBaseError):

    

    keyid: str

    username: str





@dataclass(frozen=True, slots=True)

class GpgBadSig(GpgBaseError):

    

    keyid: str

    username: str





@dataclass(frozen=True, slots=True)

class GpgErrSig(GpgBaseError):

    

    keyid: str

    pkalgo: int

    hashalgo: int

    sig_class: str

    time: int

    rc: int

    fpr: str





@dataclass(frozen=True, slots=True)

class GpgNoPubkey(GpgBaseError):

    

    keyid: str





@dataclass(frozen=True, slots=True)

class GpgMissingPassPhrase(GpgBaseError):

    





@dataclass(frozen=True, slots=True)

class GpgBadPassphrase(GpgBaseError):

    

    keyid: str





@dataclass(frozen=True, slots=True)

class GpgNoData(GpgBaseError):

    

    what: str





@dataclass(frozen=True, slots=True)

class GpgUnexpected(GpgBaseError):

    

    what: str





@dataclass(frozen=True, slots=True)

class GpgError(GpgBaseError):

    

    location: str

    code: int

    more: str = ""





@dataclass(frozen=True, slots=True)

class GpgFailure(GpgBaseError):

    

    location: str

    code: int





@dataclass(frozen=True, slots=True)

class GpgBadArmor(GpgBaseError):

    





@dataclass(frozen=True, slots=True)

class GpgKeyExpired(GpgBaseError):

    

    timestamp: int





@dataclass(frozen=True, slots=True)

class GpgKeyRevoked(GpgBaseError):

    





@dataclass(frozen=True, slots=True)

class GpgNoSecKey(GpgBaseError):

    

    keyid: str





GPG_ERROR_MAP = {

    'EXPSIG': GpgExpSig,

    'EXPKEYSIG': GpgExpKeySig,

    'REVKEYSIG': GpgRevKeySig,

    'BADSIG': GpgBadSig,

    'ERRSIG': GpgErrSig,

    'NO_PUBKEY': GpgNoPubkey,

    'MISSING_PASSPHRASE': GpgMissingPassPhrase,

    'BAD_PASSPHRASE': GpgBadPassphrase,

    'NODATA': GpgNoData,

    'UNEXPECTED': GpgUnexpected,

    'ERROR': GpgError,

    'FAILURE': GpgFailure,

    'BADARMOR': GpgBadArmor,

    'KEYEXPIRED': GpgKeyExpired,

    'KEYREVOKED': GpgKeyRevoked,

    'NO_SECKEY': GpgNoSecKey,

}

