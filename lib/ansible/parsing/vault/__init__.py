                                              

                                              

                                                  

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import fcntl

import functools

import os

import random

import shlex

import shutil

import subprocess

import sys

import tempfile

import warnings

import typing as t



from binascii import hexlify

from binascii import unhexlify

from binascii import Error as BinasciiError



from ansible.module_utils._internal._datatag import (

    AnsibleTagHelper, AnsibleTaggedObject, _AnsibleTagsMapping, _EmptyROInternalTagsMapping, _EMPTY_INTERNAL_TAGS_MAPPING,

)

from ansible._internal._templating import _jinja_common

from ansible._internal._datatag._tags import Origin, VaultedValue, TrustedAsTemplate



HAS_CRYPTOGRAPHY = False

CRYPTOGRAPHY_BACKEND = None

try:

    with warnings.catch_warnings():

        warnings.simplefilter("ignore", DeprecationWarning)

        from cryptography.exceptions import InvalidSignature

    from cryptography.hazmat.backends import default_backend

    from cryptography.hazmat.primitives import hashes, padding

    from cryptography.hazmat.primitives.hmac import HMAC

    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

    from cryptography.hazmat.primitives.ciphers import (

        Cipher as C_Cipher, algorithms, modes

    )

    CRYPTOGRAPHY_BACKEND = default_backend()

    HAS_CRYPTOGRAPHY = True

except ImportError:

    pass



from ansible.errors import AnsibleError, AnsibleAssertionError

from ansible import constants as C

from ansible.module_utils.common.text.converters import to_bytes, to_text, to_native

from ansible.utils.display import Display

from ansible.utils.path import makedirs_safe, unfrackpath



display = Display()





b_HEADER = b'$ANSIBLE_VAULT'

CIPHER_ALLOWLIST = frozenset((u'AES256',))

CIPHER_WRITE_ALLOWLIST = frozenset((u'AES256',))

                                                                             

                                              



NEED_CRYPTO_LIBRARY = "ansible-vault requires the cryptography library in order to function"





class AnsibleVaultError(AnsibleError):

    pass





class AnsibleVaultPasswordError(AnsibleVaultError):

    pass





class AnsibleVaultFormatError(AnsibleError):

    pass





def is_encrypted(data):

    

    try:

                                                                         

                

        b_data = to_bytes(to_text(data, encoding='ascii', errors='strict', nonstring='strict'), encoding='ascii', errors='strict')

    except (UnicodeError, TypeError):

                                                                           

                                                        

                                                              

        return False



    if b_data.startswith(b_HEADER):

        return True

    return False





def is_encrypted_file(file_obj, start_pos=0, count=len(b_HEADER)):

    

                                                                   

    current_position = file_obj.tell()

    try:

        file_obj.seek(start_pos)

        return is_encrypted(file_obj.read(count))



    finally:

        file_obj.seek(current_position)





def _parse_vaulttext_envelope(b_vaulttext_envelope, default_vault_id=None):



    b_tmpdata = b_vaulttext_envelope.splitlines()

    b_tmpheader = b_tmpdata[0].strip().split(b';')



    b_version = b_tmpheader[1].strip()

    cipher_name = to_text(b_tmpheader[2].strip())

    vault_id = default_vault_id



                                                                             

                                  

    if len(b_tmpheader) >= 4:

        vault_id = to_text(b_tmpheader[3].strip())



    b_ciphertext = b''.join(b_tmpdata[1:])

                                                     

    b_ciphertext = AnsibleTagHelper.tag_copy(b_vaulttext_envelope, b_ciphertext)



    return b_ciphertext, b_version, cipher_name, vault_id





def parse_vaulttext_envelope(b_vaulttext_envelope, default_vault_id=None):

    

                     

    default_vault_id = default_vault_id or C.DEFAULT_VAULT_IDENTITY



    try:

        return _parse_vaulttext_envelope(b_vaulttext_envelope, default_vault_id)

    except Exception as ex:

        raise AnsibleVaultFormatError("Vault envelope format error.", obj=b_vaulttext_envelope) from ex





def format_vaulttext_envelope(b_ciphertext, cipher_name, version=None, vault_id=None):

    



    if not cipher_name:

        raise AnsibleError("the cipher must be set before adding a header")



    version = version or '1.1'



                                                                                     

    if vault_id and vault_id != u'default':

        version = '1.2'



    b_version = to_bytes(version, 'utf-8', errors='strict')

    b_vault_id = to_bytes(vault_id, 'utf-8', errors='strict')

    b_cipher_name = to_bytes(cipher_name, 'utf-8', errors='strict')



    header_parts = [b_HEADER,

                    b_version,

                    b_cipher_name]



    if b_version == b'1.2' and b_vault_id:

        header_parts.append(b_vault_id)



    header = b';'.join(header_parts)



    b_vaulttext = [header]

    b_vaulttext += [b_ciphertext[i:i + 80] for i in range(0, len(b_ciphertext), 80)]

    b_vaulttext += [b'']

    b_vaulttext = b'\n'.join(b_vaulttext)



    return b_vaulttext





def _unhexlify(b_data):

    try:

                                                         

        return AnsibleTagHelper.tag_copy(b_data, unhexlify(b_data))

    except (BinasciiError, TypeError) as ex:

        raise AnsibleVaultFormatError('Vault format unhexlify error.', obj=b_data) from ex





def _parse_vaulttext(b_vaulttext):

    b_vaulttext = _unhexlify(b_vaulttext)

    b_salt, b_crypted_hmac, b_ciphertext = b_vaulttext.split(b"\n", 2)

    b_salt = _unhexlify(b_salt)

    b_ciphertext = _unhexlify(b_ciphertext)



    return b_ciphertext, b_salt, b_crypted_hmac





def parse_vaulttext(b_vaulttext):

    

                                  

    try:

        return _parse_vaulttext(b_vaulttext)

    except AnsibleVaultFormatError:

        raise

    except Exception as ex:

        raise AnsibleVaultFormatError("Vault vaulttext format error.", obj=b_vaulttext) from ex





def verify_secret_is_not_empty(secret, msg=None):

    

    msg = msg or 'Invalid vault password was provided'

    if not secret:

        raise AnsibleVaultPasswordError(msg)





class VaultSecret:

    



    def __init__(self, _bytes=None):

                                                 

        self._bytes = _bytes



    @property

    def bytes(self):

        

        return self._bytes



    def load(self):

        return self._bytes





class PromptVaultSecret(VaultSecret):

    default_prompt_formats = ["Vault password (%s): "]



    def __init__(self, _bytes=None, vault_id=None, prompt_formats=None):

        super(PromptVaultSecret, self).__init__(_bytes=_bytes)

        self.vault_id = vault_id



        if prompt_formats is None:

            self.prompt_formats = self.default_prompt_formats

        else:

            self.prompt_formats = prompt_formats



    @property

    def bytes(self):

        return self._bytes



    def load(self):

        self._bytes = self.ask_vault_passwords()



    def ask_vault_passwords(self):

        b_vault_passwords = []



        for prompt_format in self.prompt_formats:

            prompt = prompt_format % {'vault_id': self.vault_id}

            try:

                vault_pass = display.prompt(prompt, private=True)

            except EOFError:

                raise AnsibleVaultError('EOFError (ctrl-d) on prompt for (%s)' % self.vault_id)



            verify_secret_is_not_empty(vault_pass)



            b_vault_pass = to_bytes(vault_pass, errors='strict', nonstring='simplerepr').strip()

            b_vault_passwords.append(b_vault_pass)



                                                                                   

        for b_vault_password in b_vault_passwords:

            self.confirm(b_vault_passwords[0], b_vault_password)



        if b_vault_passwords:

            return b_vault_passwords[0]



        return None



    def confirm(self, b_vault_pass_1, b_vault_pass_2):

                                                          



        if b_vault_pass_1 != b_vault_pass_2:

                                            

            raise AnsibleError("Passwords do not match")





def script_is_client(filename):

    



                                                                                   

                                                                                   

    script_name, dummy = os.path.splitext(filename)



                                                       

    if script_name.endswith('-client'):

        return True



    return False





def get_file_vault_secret(filename=None, vault_id=None, encoding=None, loader=None):

    



                                                                              

                                                                          

                                                          

                                                                                         

    this_path = unfrackpath(filename, follow=False)

    if not os.path.exists(this_path):

        raise AnsibleError("The vault password file %s was not found" % this_path)



    if os.path.isdir(this_path):

        raise AnsibleError(f"The vault password file provided '{this_path}' can not be a directory")



                     

    if loader.is_executable(this_path):



        if script_is_client(filename):

                                                                

            display.vvvv(u'The vault password file %s is a client script.' % to_text(this_path))

                                                        

            return ClientScriptVaultSecret(filename=this_path, vault_id=vault_id, encoding=encoding, loader=loader)



                                                                           

        return ScriptVaultSecret(filename=this_path, encoding=encoding, loader=loader)



    return FileVaultSecret(filename=this_path, encoding=encoding, loader=loader)





                                                                                           

class FileVaultSecret(VaultSecret):

    def __init__(self, filename=None, encoding=None, loader=None):

        super(FileVaultSecret, self).__init__()

        self.filename = filename

        self.loader = loader



        self.encoding = encoding or 'utf8'



                                                                             

        self._bytes = None

        self._text = None



    @property

    def bytes(self):

        if self._bytes:

            return self._bytes

        if self._text:

            return self._text.encode(self.encoding)

        return None



    def load(self):

        self._bytes = self._read_file(self.filename)



    def _read_file(self, filename):

        



                                               

        try:

            with open(filename, "rb") as f:

                vault_pass = f.read().strip()

        except OSError as ex:

            raise AnsibleError(f"Could not read vault password file {filename!r}.") from ex



        b_vault_data, dummy = self.loader._decrypt_if_vault_data(vault_pass)



        vault_pass = b_vault_data.strip(b'\r\n')



        verify_secret_is_not_empty(vault_pass,

                                   msg='Invalid vault password was provided from file (%s)' % filename)



        return vault_pass



    def __repr__(self):

        if self.filename:

            return "%s(filename='%s')" % (self.__class__.__name__, self.filename)

        return "%s()" % (self.__class__.__name__)





class ScriptVaultSecret(FileVaultSecret):

    def _read_file(self, filename):

        if not self.loader.is_executable(filename):

            raise AnsibleVaultError("The vault password script %s was not executable" % filename)



        command = self._build_command()



        stdout, stderr, p = self._run(command)



        self._check_results(stdout, stderr, p)



        vault_pass = stdout.strip(b'\r\n')



        empty_password_msg = 'Invalid vault password was provided from script (%s)' % filename

        verify_secret_is_not_empty(vault_pass, msg=empty_password_msg)



        return vault_pass



    def _run(self, command):

        try:

                                                                                                  

            p = subprocess.Popen(command, stdout=subprocess.PIPE)

        except OSError as e:

            msg_format = "Problem running vault password script %s (%s)."
                " If this is not a script, remove the executable bit from the file."

            msg = msg_format % (self.filename, e)



            raise AnsibleError(msg)



        stdout, stderr = p.communicate()

        return stdout, stderr, p



    def _check_results(self, stdout, stderr, popen):

        if popen.returncode != 0:

            raise AnsibleError("Vault password script %s returned non-zero (%s): %s" %

                               (self.filename, popen.returncode, stderr))



    def _build_command(self):

        return [self.filename]





class ClientScriptVaultSecret(ScriptVaultSecret):

    VAULT_ID_UNKNOWN_RC = 2



    def __init__(self, filename=None, encoding=None, loader=None, vault_id=None):

        super(ClientScriptVaultSecret, self).__init__(filename=filename,

                                                      encoding=encoding,

                                                      loader=loader)

        self._vault_id = vault_id

        display.vvvv(u'Executing vault password client script: %s --vault-id %s' % (to_text(filename), to_text(vault_id)))



    def _run(self, command):

        try:

            p = subprocess.Popen(command,

                                 stdout=subprocess.PIPE,

                                 stderr=subprocess.PIPE)

        except OSError as e:

            msg_format = "Problem running vault password client script %s (%s)."
                " If this is not a script, remove the executable bit from the file."

            msg = msg_format % (self.filename, e)



            raise AnsibleError(msg)



        stdout, stderr = p.communicate()

        return stdout, stderr, p



    def _check_results(self, stdout, stderr, popen):

        if popen.returncode == self.VAULT_ID_UNKNOWN_RC:

            raise AnsibleError('Vault password client script %s did not find a secret for vault-id=%s: %s' %

                               (self.filename, self._vault_id, stderr))



        if popen.returncode != 0:

            raise AnsibleError("Vault password client script %s returned non-zero (%s) when getting secret for vault-id=%s: %s" %

                               (self.filename, popen.returncode, self._vault_id, stderr))



    def _build_command(self):

        command = [self.filename]

        if self._vault_id:

            command.extend(['--vault-id', self._vault_id])



        return command



    def __repr__(self):

        if self.filename:

            return "%s(filename='%s', vault_id='%s')" %
                (self.__class__.__name__, self.filename, self._vault_id)

        return "%s()" % (self.__class__.__name__)





def match_secrets(secrets, target_vault_ids):

    

    if not secrets:

        return []



    matches = [(vault_id, secret) for vault_id, secret in secrets if vault_id in target_vault_ids]

    return matches





def match_best_secret(secrets, target_vault_ids):

    

    matches = match_secrets(secrets, target_vault_ids)

    if matches:

        return matches[0]

                      

    return None





def match_encrypt_vault_id_secret(secrets, encrypt_vault_id=None):

                                                      

    display.vvvv(u'encrypt_vault_id=%s' % to_text(encrypt_vault_id))



    if encrypt_vault_id is None:

        raise AnsibleError('match_encrypt_vault_id_secret requires a non None encrypt_vault_id')



    encrypt_vault_id_matchers = [encrypt_vault_id]

    encrypt_secret = match_best_secret(secrets, encrypt_vault_id_matchers)



                                                  

    if encrypt_secret:

        return encrypt_secret



                                                                      

                                             

    raise AnsibleVaultError('Did not find a match for --encrypt-vault-id=%s in the known vault-ids %s' % (encrypt_vault_id,

                                                                                                          [_v for _v, _vs in secrets]))





def match_encrypt_secret(secrets, encrypt_vault_id=None):

    



    display.vvvv(u'encrypt_vault_id=%s' % to_text(encrypt_vault_id))

                                                      

    if encrypt_vault_id:

        return match_encrypt_vault_id_secret(secrets,

                                             encrypt_vault_id=encrypt_vault_id)



                                                                               

                                                       

    _vault_id_matchers = [_vault_id for _vault_id, dummy in secrets]

    best_secret = match_best_secret(secrets, _vault_id_matchers)



                                      

    return best_secret





class VaultLib:

    def __init__(self, secrets=None):

        self.secrets = secrets or []

        self.cipher_name = None

        self.b_version = b'1.2'



    @staticmethod

    def is_encrypted(vaulttext):

        return is_encrypted(vaulttext)



    def encrypt(self, plaintext, secret=None, vault_id=None, salt=None):

        



        if secret is None:

            if self.secrets:

                dummy, secret = match_encrypt_secret(self.secrets)

            else:

                raise AnsibleVaultError("A vault password must be specified to encrypt data")



        b_plaintext = to_bytes(plaintext, errors='surrogate_or_strict')



        if is_encrypted(b_plaintext):

            raise AnsibleError("input is already encrypted")



        if not self.cipher_name or self.cipher_name not in CIPHER_WRITE_ALLOWLIST:

            self.cipher_name = u"AES256"



        try:

            this_cipher = CIPHER_MAPPING[self.cipher_name]()

        except KeyError:

            raise AnsibleError(u"{0} cipher could not be found".format(self.cipher_name))



                      

        if vault_id:

            display.vvvvv(u'Encrypting with vault_id "%s" and vault secret %s' % (to_text(vault_id), to_text(secret)))

        else:

            display.vvvvv(u'Encrypting without a vault_id using vault secret %s' % to_text(secret))



        b_ciphertext = this_cipher.encrypt(b_plaintext, secret, salt)



                                                

        b_vaulttext = format_vaulttext_envelope(b_ciphertext,

                                                self.cipher_name,

                                                vault_id=vault_id)

        return b_vaulttext



    def decrypt(self, vaulttext):

        

        plaintext, vault_id, vault_secret = self.decrypt_and_get_vault_id(vaulttext)

        return plaintext



    def decrypt_and_get_vault_id(self, vaulttext):

        

        origin = Origin.get_tag(vaulttext)



        b_vaulttext = to_bytes(vaulttext, nonstring='error')                                                                               



        if self.secrets is None:

            raise AnsibleVaultError("A vault password must be specified to decrypt data.", obj=vaulttext)



        if not is_encrypted(b_vaulttext):

            raise AnsibleVaultError("Input is not vault encrypted data.", obj=vaulttext)



        b_vaulttext, dummy, cipher_name, vault_id = parse_vaulttext_envelope(b_vaulttext)



                                                                             

                                                       

        if cipher_name in CIPHER_ALLOWLIST:

            this_cipher = CIPHER_MAPPING[cipher_name]()

        else:

            raise AnsibleVaultError(f"Cipher {cipher_name!r} could not be found.", obj=vaulttext)



        if not self.secrets:

            raise AnsibleVaultError('Attempting to decrypt but no vault secrets found.', obj=vaulttext)



                                                                                                     

                                                                                                        

                                                                                                             

                                                                                                         

                                                                                   



                                                                                             

                                                                                      

                            



        vault_id_matchers = []



        if vault_id:

            display.vvvvv(u'Found a vault_id (%s) in the vaulttext' % to_text(vault_id))

            vault_id_matchers.append(vault_id)

            _matches = match_secrets(self.secrets, vault_id_matchers)

            if _matches:

                display.vvvvv(u'We have a secret associated with vault id (%s), will try to use to decrypt %s' % (to_text(vault_id), to_text(origin)))

            else:

                display.vvvvv(u'Found a vault_id (%s) in the vault text, but we do not have a associated secret (--vault-id)' % to_text(vault_id))



                                                                                                                        

                                  

        if not C.DEFAULT_VAULT_ID_MATCH:

                                                                                  

            vault_id_matchers.extend([_vault_id for _vault_id, _dummy in self.secrets if _vault_id != vault_id])



        matched_secrets = match_secrets(self.secrets, vault_id_matchers)



                                                  

        for vault_secret_id, vault_secret in matched_secrets:

            display.vvvvv(u'Trying to use vault secret=(%s) id=%s to decrypt %s' % (to_text(vault_secret), to_text(vault_secret_id), to_text(origin)))



            try:

                                                        

                display.vvvv(u'Trying secret %s for vault_id=%s' % (to_text(vault_secret), to_text(vault_secret_id)))

                b_plaintext = this_cipher.decrypt(b_vaulttext, vault_secret)

                                                                 

                b_plaintext = AnsibleTagHelper.tag_copy(vaulttext, b_plaintext)

                if b_plaintext is not None:

                    vault_id_used = vault_secret_id

                    vault_secret_used = vault_secret

                    file_slug = ''

                    if origin:

                        file_slug = ' of "%s"' % origin

                    display.vvvvv(

                        u'Decrypt%s successful with secret=%s and vault_id=%s' % (to_text(file_slug), to_text(vault_secret), to_text(vault_secret_id))

                    )

                    break

            except AnsibleVaultFormatError:

                raise

            except AnsibleError as e:

                display.vvvv(u'Tried to use the vault secret (%s) to decrypt (%s) but it failed. Error: %s' %

                             (to_text(vault_secret_id), to_text(origin), e))

                continue

        else:

            raise AnsibleVaultError("Decryption failed (no vault secrets were found that could decrypt).", obj=vaulttext)



        return b_plaintext, vault_id_used, vault_secret_used





class VaultEditor:



    def __init__(self, vault=None):

                                                                                                

        self.vault = vault or VaultLib()



                                                 

    def _shred_file_custom(self, tmp_path):

        



        file_len = os.path.getsize(tmp_path)



        if file_len > 0:                                  

            max_chunk_len = min(1024 * 1024 * 2, file_len)



            passes = 3

            with open(tmp_path, "wb") as fh:

                for dummy in range(passes):

                    fh.seek(0, 0)

                                                                             

                    chunk_len = random.randint(max_chunk_len // 2, max_chunk_len)

                    data = os.urandom(chunk_len)



                    for dummy in range(0, file_len // chunk_len):

                        fh.write(data)

                    fh.write(data[:file_len % chunk_len])



                                                                                           

                    if fh.tell() != file_len:

                        raise AnsibleAssertionError()



                    os.fsync(fh)



    def _shred_file(self, tmp_path):

        



        if not os.path.isfile(tmp_path):

                                  

            return



        try:

            r = subprocess.call(['shred', tmp_path])

        except (OSError, ValueError):

                                                                                  

                                                                      

                                                                              

                                                                      

                              

            r = 1



        if r != 0:

                                                                                       

            self._shred_file_custom(tmp_path)



        os.remove(tmp_path)



    def _edit_file_helper(self, filename, secret, existing_data=None, force_save=False, vault_id=None):



                           

        root, ext = os.path.splitext(os.path.realpath(filename))

        fd, tmp_path = tempfile.mkstemp(suffix=ext, dir=C.DEFAULT_LOCAL_TMP)



        cmd = self._editor_shell_command(tmp_path)

        try:

            if existing_data:

                self.write_data(existing_data, fd, shred=False)

        except Exception:

                                                             

            self._shred_file(tmp_path)

            raise

        finally:

            os.close(fd)



        try:

                                                          

            subprocess.call(cmd)

        except Exception as e:

                                                             

            self._shred_file(tmp_path)

            raise AnsibleError('Unable to execute the command "%s": %s' % (' '.join(cmd), to_native(e)))



        b_tmpdata = self.read_data(tmp_path)



                                                   

        if force_save or existing_data != b_tmpdata:



                                                   

                                                         

                                       

            b_ciphertext = self.vault.encrypt(b_tmpdata, secret, vault_id=vault_id)

            self.write_data(b_ciphertext, tmp_path)



                                         

            self.shuffle_files(tmp_path, filename)

            display.vvvvv(u'Saved edited file "%s" encrypted using %s and  vault id "%s"' % (to_text(filename), to_text(secret), to_text(vault_id)))



                                

        self._shred_file(tmp_path)



    def _real_path(self, filename):

                                                        

        if filename == '-':

            return filename



        real_path = os.path.realpath(filename)

        return real_path



    def encrypt_bytes(self, b_plaintext, secret, vault_id=None):



        b_ciphertext = self.vault.encrypt(b_plaintext, secret, vault_id=vault_id)



        return b_ciphertext



    def encrypt_file(self, filename, secret, vault_id=None, output_file=None):



                                                                       

                                                 



                            

        filename = self._real_path(filename)



        b_plaintext = self.read_data(filename)

        b_ciphertext = self.vault.encrypt(b_plaintext, secret, vault_id=vault_id)

        self.write_data(b_ciphertext, output_file or filename)



    def decrypt_file(self, filename, output_file=None):



                            

        filename = self._real_path(filename)



        ciphertext = self.read_data(filename)



        try:

            plaintext = self.vault.decrypt(ciphertext)

        except AnsibleError as e:

            raise AnsibleError("%s for %s" % (to_native(e), to_native(filename)))

        self.write_data(plaintext, output_file or filename, shred=False)



    def create_file(self, filename, secret, vault_id=None):

        



        dirname = os.path.dirname(filename)

        if dirname and not os.path.exists(dirname):

            display.warning(u"%s does not exist, creating..." % to_text(dirname))

            makedirs_safe(dirname)



                                                                            

                                   

        if os.path.isfile(filename):

            raise AnsibleError("%s exists, please use 'edit' instead" % filename)



        self._edit_file_helper(filename, secret, vault_id=vault_id)



    def edit_file(self, filename):

        vault_id_used = None

        vault_secret_used = None

                            

        filename = self._real_path(filename)



        b_vaulttext = self.read_data(filename)



                                             

        vaulttext = to_text(b_vaulttext)



        try:

                                                              

                                                    

            plaintext, vault_id_used, vault_secret_used = self.vault.decrypt_and_get_vault_id(vaulttext)

        except AnsibleError as e:

            raise AnsibleError("%s for %s" % (to_native(e), to_native(filename)))



                                                                                            

                                                    

        dummy, dummy, cipher_name, vault_id = parse_vaulttext_envelope(b_vaulttext)



                                                                            

                                                                                               

                                                                  



                                                                   

        force_save = (cipher_name not in CIPHER_WRITE_ALLOWLIST)



                                                               

        self._edit_file_helper(filename, vault_secret_used, existing_data=plaintext, force_save=force_save, vault_id=vault_id)



    def plaintext(self, filename):



        b_vaulttext = self.read_data(filename)

        vaulttext = to_text(b_vaulttext)



        try:

            plaintext = self.vault.decrypt(vaulttext)

            return plaintext

        except AnsibleError as e:

            raise AnsibleVaultError("%s for %s" % (to_native(e), to_native(filename)))



                                           

    def rekey_file(self, filename, new_vault_secret, new_vault_id=None):



                            

        filename = self._real_path(filename)



        prev = os.stat(filename)

        b_vaulttext = self.read_data(filename)

        vaulttext = to_text(b_vaulttext)



        display.vvvvv(u'Rekeying file "%s" to with new vault-id "%s" and vault secret %s' %

                      (to_text(filename), to_text(new_vault_id), to_text(new_vault_secret)))

        try:

            plaintext, vault_id_used, _dummy = self.vault.decrypt_and_get_vault_id(vaulttext)

        except AnsibleError as e:

            raise AnsibleError("%s for %s" % (to_native(e), to_native(filename)))



                                                    

        if new_vault_secret is None:

            raise AnsibleError('The value for the new_password to rekey %s with is not valid' % filename)



                                                                                               



                                                                           

                                                                                     

                                                                                                       



                                                                                              

                                                   

        new_vault = VaultLib(secrets={})

        b_new_vaulttext = new_vault.encrypt(plaintext, new_vault_secret, vault_id=new_vault_id)



        self.write_data(b_new_vaulttext, filename)



                              

        os.chmod(filename, prev.st_mode)

        os.chown(filename, prev.st_uid, prev.st_gid)



        display.vvvvv(u'Rekeyed file "%s" (decrypted with vault id "%s") was encrypted with new vault-id "%s" and vault secret %s' %

                      (to_text(filename), to_text(vault_id_used), to_text(new_vault_id), to_text(new_vault_secret)))



    def read_data(self, filename):



        try:

            if filename == '-':

                data = Origin(description='<stdin>').tag(sys.stdin.buffer.read())

            else:

                filename = os.path.abspath(filename)



                with open(filename, "rb") as fh:

                    data = Origin(path=filename).tag(fh.read())

        except Exception as e:

            msg = to_native(e)

            if not msg:

                msg = repr(e)

            raise AnsibleError('Unable to read source file (%s): %s' % (to_native(filename), msg))



        return data



    def write_data(self, data, thefile, shred=True, mode=0o600):

                                                                                

        

                                                                                     

        b_file_data = to_bytes(data, errors='strict')



                                                              

        is_fd = False

        try:

            is_fd = (isinstance(thefile, int) and fcntl.fcntl(thefile, fcntl.F_GETFD) != -1)

        except Exception:

            pass



        if is_fd:

                                                                                               

                                                                   

            os.ftruncate(thefile, 0)

            os.write(thefile, b_file_data)

        elif thefile == '-':

                                                                                           

                                                                                              

                                                                

            output = getattr(sys.stdout, 'buffer', sys.stdout)

            output.write(b_file_data)

        else:

            if not os.access(os.path.dirname(thefile), os.W_OK):

                raise AnsibleError("Destination '%s' not writable" % (os.path.dirname(thefile)))

                                                                                                 

            if os.path.isfile(thefile):

                if shred:

                    self._shred_file(thefile)

                else:

                    os.remove(thefile)



                                                               

            current_umask = os.umask(0o077)

            try:

                try:

                                                         

                    fd = os.open(thefile, os.O_CREAT | os.O_EXCL | os.O_RDWR | os.O_TRUNC, mode)

                except FileExistsError as ex:

                    raise AnsibleError('Vault file got recreated while we were operating on it.') from ex

                except OSError as ex:

                    raise AnsibleError('Problem creating temporary vault file.') from ex



                try:

                                                                              

                    os.ftruncate(fd, 0)

                    os.write(fd, b_file_data)

                except OSError as e:

                    raise AnsibleError('Unable to write to temporary vault file: %s' % to_native(e))

                finally:

                                                                                    

                    os.close(fd)

            finally:

                os.umask(current_umask)



    def shuffle_files(self, src, dest):

        prev = None

                                 

        if os.path.isfile(dest):

            prev = os.stat(dest)

                                                                   

            os.remove(dest)

        shutil.move(src, dest)



                                     

        if prev is not None:

                                         

            os.chmod(dest, prev.st_mode)

            os.chown(dest, prev.st_uid, prev.st_gid)



    def _editor_shell_command(self, filename):

        env_editor = C.config.get_config_value('EDITOR')

        editor = shlex.split(env_editor)

        editor.append(filename)



        return editor





                                        

                                        

                                        



class VaultAES256:



    



                                                                                 



                                                                    



    def __init__(self):

        if not HAS_CRYPTOGRAPHY:

            raise AnsibleError(NEED_CRYPTO_LIBRARY)



    @staticmethod

    def _create_key_cryptography(b_password, b_salt, key_length, iv_length):

        kdf = PBKDF2HMAC(

            algorithm=hashes.SHA256(),

            length=2 * key_length + iv_length,

            salt=b_salt,

            iterations=10000,

            backend=CRYPTOGRAPHY_BACKEND)

        b_derivedkey = kdf.derive(b_password)



        return b_derivedkey



    @classmethod

    @functools.cache                                                                              

    def _gen_key_initctr(cls, b_password, b_salt):

                                       

        key_length = 32



        if HAS_CRYPTOGRAPHY:

                                                                                   

            iv_length = algorithms.AES.block_size // 8



            b_derivedkey = cls._create_key_cryptography(b_password, b_salt, key_length, iv_length)

            b_iv = b_derivedkey[(key_length * 2):(key_length * 2) + iv_length]

        else:

            raise AnsibleError(NEED_CRYPTO_LIBRARY + '(Detected in initctr)')



        b_key1 = b_derivedkey[:key_length]

        b_key2 = b_derivedkey[key_length:(key_length * 2)]



        return b_key1, b_key2, b_iv



    @staticmethod

    def _encrypt_cryptography(b_plaintext, b_key1, b_key2, b_iv):

        cipher = C_Cipher(algorithms.AES(b_key1), modes.CTR(b_iv), CRYPTOGRAPHY_BACKEND)

        encryptor = cipher.encryptor()

        padder = padding.PKCS7(algorithms.AES.block_size).padder()

        b_ciphertext = encryptor.update(padder.update(b_plaintext) + padder.finalize())

        b_ciphertext += encryptor.finalize()



                                       

        hmac = HMAC(b_key2, hashes.SHA256(), CRYPTOGRAPHY_BACKEND)

        hmac.update(b_ciphertext)

        b_hmac = hmac.finalize()



        return to_bytes(hexlify(b_hmac), errors='surrogate_or_strict'), hexlify(b_ciphertext)



    @classmethod

    def _get_salt(cls):

        custom_salt = C.config.get_config_value('VAULT_ENCRYPT_SALT')

        if not custom_salt:

            custom_salt = os.urandom(32)

        return to_bytes(custom_salt)



    @classmethod

    def encrypt(cls, b_plaintext, secret, salt=None):



        if secret is None:

            raise AnsibleVaultError('The secret passed to encrypt() was None')



        if salt is None:

            b_salt = cls._get_salt()

        elif not salt:

            raise AnsibleVaultError('Empty or invalid salt passed to encrypt()')

        else:

            b_salt = to_bytes(salt)



        b_password = secret.bytes

        b_key1, b_key2, b_iv = cls._gen_key_initctr(b_password, b_salt)



        if HAS_CRYPTOGRAPHY:

            b_hmac, b_ciphertext = cls._encrypt_cryptography(b_plaintext, b_key1, b_key2, b_iv)

        else:

            raise AnsibleError(NEED_CRYPTO_LIBRARY + '(Detected in encrypt)')



        b_vaulttext = b'\n'.join([hexlify(b_salt), b_hmac, b_ciphertext])

                                                                             

                       

        b_vaulttext = hexlify(b_vaulttext)

        return b_vaulttext



    @classmethod

    def _decrypt_cryptography(cls, b_ciphertext, b_crypted_hmac, b_key1, b_key2, b_iv):

                                                                          

                                            

        hmac = HMAC(b_key2, hashes.SHA256(), CRYPTOGRAPHY_BACKEND)

        hmac.update(b_ciphertext)

        try:

            hmac.verify(_unhexlify(b_crypted_hmac))

        except InvalidSignature as e:

            raise AnsibleVaultError('HMAC verification failed: %s' % e)



        cipher = C_Cipher(algorithms.AES(b_key1), modes.CTR(b_iv), CRYPTOGRAPHY_BACKEND)

        decryptor = cipher.decryptor()

        unpadder = padding.PKCS7(128).unpadder()

        b_plaintext = unpadder.update(

            decryptor.update(b_ciphertext) + decryptor.finalize()

        ) + unpadder.finalize()



        return b_plaintext



    @staticmethod

    def _is_equal(b_a, b_b):

        

        if not (isinstance(b_a, bytes) and isinstance(b_b, bytes)):

            raise TypeError('_is_equal can only be used to compare two byte strings')



                                                         

        if len(b_a) != len(b_b):

            return False



        result = 0

        for b_x, b_y in zip(b_a, b_b):

            result |= b_x ^ b_y

        return result == 0



    @classmethod

    def decrypt(cls, b_vaulttext, secret):



        b_ciphertext, b_salt, b_crypted_hmac = parse_vaulttext(b_vaulttext)



                                                                                     

                                                                                       

                                                                                     

                                                                                                   

        b_password = secret.bytes



        b_key1, b_key2, b_iv = cls._gen_key_initctr(b_password, b_salt)



        if HAS_CRYPTOGRAPHY:

            b_plaintext = cls._decrypt_cryptography(b_ciphertext, b_crypted_hmac, b_key1, b_key2, b_iv)

        else:

            raise AnsibleError(NEED_CRYPTO_LIBRARY + '(Detected in decrypt)')



        return b_plaintext





                                                                       

                         

CIPHER_MAPPING = {

    u'AES256': VaultAES256,

}





class VaultSecretsContext:

    

    _current: t.ClassVar[t.Self | None] = None



    def __init__(self, secrets: list[tuple[str, VaultSecret]]) -> None:

        self.secrets = secrets



    @classmethod

    def initialize(cls, value: t.Self) -> None:

        

        if cls._current:

            raise RuntimeError(f"The {cls.__name__} context is already initialized.")



        cls._current = value



    @classmethod

    def current(cls, optional: bool = False) -> t.Self:

        

        if not cls._current and not optional:

            raise ReferenceError(f"A required {cls.__name__} context is not active.")



        return cls._current





@t.final

class EncryptedString(AnsibleTaggedObject):

    



    __slots__ = ('_ciphertext', '_plaintext', '_ansible_tags_mapping')



    _subclasses_native_type: t.ClassVar[bool] = False

    _empty_tags_as_native: t.ClassVar[bool] = False



    _ciphertext: str

    _plaintext: str | None

    _ansible_tags_mapping: _AnsibleTagsMapping | _EmptyROInternalTagsMapping



    def __init__(self, *, ciphertext: str) -> None:

        if type(ciphertext) is not str:                                         

            raise TypeError(f'ciphertext must be {str} instead of {type(ciphertext)}')



        object.__setattr__(self, '_ciphertext', ciphertext)

        object.__setattr__(self, '_plaintext', None)

        object.__setattr__(self, '_ansible_tags_mapping', _EMPTY_INTERNAL_TAGS_MAPPING)



    @classmethod

    def _instance_factory(cls, value: t.Any, tags_mapping: _AnsibleTagsMapping) -> EncryptedString:

        instance = EncryptedString.__new__(EncryptedString)



                                                               

                                                           

                                                                                                     

                                                                                                   

                                                                                                              

        tags_mapping.pop(TrustedAsTemplate, None)



        object.__setattr__(instance, '_ciphertext', value._ciphertext)

        object.__setattr__(instance, '_plaintext', value._plaintext)

        object.__setattr__(instance, '_ansible_tags_mapping', tags_mapping)



        return instance



    def __setstate__(self, state: tuple[None, dict[str, t.Any]]) -> None:

        for key, value in state[1].items():

            object.__setattr__(self, key, value)



    def __delattr__(self, item: str) -> t.NoReturn:

        raise AttributeError(f'{self.__class__.__name__!r} object is read-only')



    def __setattr__(self, key: str, value: object) -> t.NoReturn:

        raise AttributeError(f'{self.__class__.__name__!r} object is read-only')



    @classmethod

    def _init_class(cls) -> None:

        

        cls._native_type = cls



        operator_method_names = (

            '__eq__',

            '__ge__',

            '__gt__',

            '__le__',

            '__lt__',

            '__ne__',

        )



        method_names = (

            '__add__',

            '__contains__',

            '__format__',

            '__getitem__',

            '__hash__',

            '__iter__',

            '__len__',

            '__mod__',

            '__mul__',

            '__rmod__',

            '__rmul__',

            'capitalize',

            'casefold',

            'center',

            'count',

            'encode',

            'endswith',

            'expandtabs',

            'find',

            'format',

            'format_map',

            'index',

            'isalnum',

            'isalpha',

            'isascii',

            'isdecimal',

            'isdigit',

            'isidentifier',

            'islower',

            'isnumeric',

            'isprintable',

            'isspace',

            'istitle',

            'isupper',

            'join',

            'ljust',

            'lower',

            'lstrip',

            'maketrans',                                                      

            'partition',

            'removeprefix',

            'removesuffix',

            'replace',

            'rfind',

            'rindex',

            'rjust',

            'rpartition',

            'rsplit',

            'rstrip',

            'split',

            'splitlines',

            'startswith',

            'strip',

            'swapcase',

            'title',

            'translate',

            'upper',

            'zfill',

        )



        for method_name in operator_method_names:

            setattr(cls, method_name, functools.partialmethod(cls._proxy_str_operator_method, getattr(str, method_name)))



        for method_name in method_names:

            setattr(cls, method_name, functools.partialmethod(cls._proxy_str_method, getattr(str, method_name)))



    def _decrypt(self) -> str:

        

        if self._plaintext is None:

            vault = VaultLib(secrets=VaultSecretsContext.current().secrets)

                                                                             

            plaintext = to_text(vault.decrypt(VaultHelper.get_ciphertext(self, with_tags=True)))                                                



                                                                                         

            plaintext = AnsibleTagHelper.tag(plaintext, AnsibleTagHelper.tags(self) | {VaultedValue(ciphertext=self._ciphertext)})



            object.__setattr__(self, '_plaintext', plaintext)



        return self._plaintext



    def _as_dict(self) -> t.Dict[str, t.Any]:

        return dict(

            value=self._ciphertext,

            tags=list(self._ansible_tags_mapping.values()),

        )



    def _native_copy(self) -> str:

        return AnsibleTagHelper.untag(self._decrypt())



    def _proxy_str_operator_method(self, method: t.Callable, other) -> t.Any:

        obj = self._decrypt()



        if type(other) is EncryptedString:                                         

            other = other._decrypt()



        return method(obj, other)



    def _proxy_str_method(self, method: t.Callable, *args, **kwargs) -> t.Any:

        obj = self._decrypt()

        return method(obj, *args, **kwargs)



    def __repr__(self) -> str:

        return f'{self.__class__.__name__}(ciphertext={self._ciphertext!r})'



    def __str__(self) -> str:

        return self._decrypt()



    def __float__(self) -> float:

        return float(self._decrypt())



    def __int__(self) -> int:

        return int(self._decrypt())



    def __radd__(self, other: t.Any) -> str:

        return other + self._decrypt()



    def __fspath__(self) -> str:

        return self._decrypt()





class VaultHelper:

    



    @staticmethod

    def get_ciphertext(value: t.Any, *, with_tags: bool) -> str | None:

        

        value_type = type(value)

        ciphertext: str | None

        tags = AnsibleTagHelper.tags(value)



        if value_type is _jinja_common.VaultExceptionMarker:

            ciphertext = value._marker_undecryptable_ciphertext

            tags = AnsibleTagHelper.tags(ciphertext)                                          

        elif value_type is EncryptedString:

            ciphertext = value._ciphertext

        elif value_type in _jinja_common.Marker._concrete_subclasses:                                                                    

            ciphertext = None

        elif vaulted_value := VaultedValue.get_tag(value):

            ciphertext = vaulted_value.ciphertext

        else:

            ciphertext = None



        if ciphertext:

            if with_tags:

                ciphertext = VaultedValue.untag(AnsibleTagHelper.tag(ciphertext, tags))

            else:

                ciphertext = AnsibleTagHelper.untag(ciphertext)



        return ciphertext

