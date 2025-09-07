                                                               

                                                        

                                                        

                                    

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
    name: ssh
    short_description: connect via SSH client binary
    description:
        - This connection plugin allows Ansible to communicate to the target machines through normal SSH command line.
        - Ansible does not expose a channel to allow communication between the user and the SSH process to accept
          a password manually to decrypt an SSH key when using this connection plugin (which is the default). The
          use of C(ssh-agent) is highly recommended.
    author: ansible (@core)
    extends_documentation_fragment:
        - connection_pipelining
    version_added: historical
    notes:
        - This plugin is mostly a wrapper to the ``ssh`` CLI utility and the exact behavior of the options depends on this tool.
          This means that the documentation provided here is subject to be overridden by the CLI tool itself.
        - Many options default to V(None) here but that only means we do not override the SSH tool's defaults and/or configuration.
          For example, if you specify the port in this plugin it will override any C(Port) entry in your C(.ssh/config).
        - The ssh CLI tool uses return code 255 as a 'connection error', this can conflict with commands/tools that
          also return 255 as an error code and will look like an 'unreachable' condition or 'connection error' to this plugin.
    options:
      host:
          description: Hostname/IP to connect to.
          default: inventory_hostname
          type: string
          vars:
               - name: inventory_hostname
               - name: ansible_host
               - name: ansible_ssh_host
      host_key_checking:
          description: Determines if SSH should reject or not a connection after checking host keys.
          default: True
          type: boolean
          ini:
              - section: defaults
                key: 'host_key_checking'
              - section: ssh_connection
                key: 'host_key_checking'
                version_added: '2.5'
          env:
              - name: ANSIBLE_HOST_KEY_CHECKING
              - name: ANSIBLE_SSH_HOST_KEY_CHECKING
                version_added: '2.5'
          vars:
              - name: ansible_host_key_checking
                version_added: '2.5'
              - name: ansible_ssh_host_key_checking
                version_added: '2.5'
      password:
          description: Authentication password for the O(remote_user). Can be supplied as CLI option.
          type: string
          vars:
              - name: ansible_password
              - name: ansible_ssh_pass
              - name: ansible_ssh_password
      password_mechanism:
          description: Mechanism to use for handling ssh password prompt
          type: string
          default: ssh_askpass
          choices:
              - ssh_askpass
              - sshpass
              - disable
          version_added: '2.19'
          env:
              - name: ANSIBLE_SSH_PASSWORD_MECHANISM
          ini:
              - {key: password_mechanism, section: ssh_connection}
          vars:
              - name: ansible_ssh_password_mechanism
      sshpass_prompt:
          description:
              - Password prompt that C(sshpass)/C(SSH_ASKPASS) should search for.
              - Supported by sshpass 1.06 and up when O(password_mechanism) set to V(sshpass).
              - Defaults to C(Enter PIN for) when pkcs11_provider is set.
              - Defaults to C(assword) when O(password_mechanism) set to V(ssh_askpass).
          default: ''
          type: string
          ini:
              - section: 'ssh_connection'
                key: 'sshpass_prompt'
          env:
              - name: ANSIBLE_SSHPASS_PROMPT
          vars:
              - name: ansible_sshpass_prompt
          version_added: '2.10'
      ssh_args:
          description: Arguments to pass to all SSH CLI tools.
          default: '-C -o ControlMaster=auto -o ControlPersist=60s'
          type: string
          ini:
              - section: 'ssh_connection'
                key: 'ssh_args'
          env:
              - name: ANSIBLE_SSH_ARGS
          vars:
              - name: ansible_ssh_args
                version_added: '2.7'
      ssh_common_args:
          description: Common extra args for all SSH CLI tools.
          type: string
          ini:
              - section: 'ssh_connection'
                key: 'ssh_common_args'
                version_added: '2.7'
          env:
              - name: ANSIBLE_SSH_COMMON_ARGS
                version_added: '2.7'
          vars:
              - name: ansible_ssh_common_args
          cli:
              - name: ssh_common_args
          default: ''
      ssh_executable:
          default: ssh
          description:
            - This defines the location of the SSH binary. It defaults to V(ssh) which will use the first SSH binary available in $PATH.
            - This option is usually not required, it might be useful when access to system SSH is restricted,
              or when using SSH wrappers to connect to remote hosts.
          type: string
          env: [{name: ANSIBLE_SSH_EXECUTABLE}]
          ini:
          - {key: ssh_executable, section: ssh_connection}
          #const: ANSIBLE_SSH_EXECUTABLE
          version_added: "2.2"
          vars:
              - name: ansible_ssh_executable
                version_added: '2.7'
      sftp_executable:
          default: sftp
          description:
            - This defines the location of the sftp binary. It defaults to V(sftp) which will use the first binary available in $PATH.
          type: string
          env: [{name: ANSIBLE_SFTP_EXECUTABLE}]
          ini:
          - {key: sftp_executable, section: ssh_connection}
          version_added: "2.6"
          vars:
              - name: ansible_sftp_executable
                version_added: '2.7'
      scp_executable:
          default: scp
          description:
            - This defines the location of the scp binary. It defaults to V(scp) which will use the first binary available in $PATH.
          type: string
          env: [{name: ANSIBLE_SCP_EXECUTABLE}]
          ini:
          - {key: scp_executable, section: ssh_connection}
          version_added: "2.6"
          vars:
              - name: ansible_scp_executable
                version_added: '2.7'
      scp_extra_args:
          description: Extra exclusive to the C(scp) CLI
          type: string
          vars:
              - name: ansible_scp_extra_args
          env:
            - name: ANSIBLE_SCP_EXTRA_ARGS
              version_added: '2.7'
          ini:
            - key: scp_extra_args
              section: ssh_connection
              version_added: '2.7'
          cli:
            - name: scp_extra_args
          default: ''
      sftp_extra_args:
          description: Extra exclusive to the C(sftp) CLI
          type: string
          vars:
              - name: ansible_sftp_extra_args
          env:
            - name: ANSIBLE_SFTP_EXTRA_ARGS
              version_added: '2.7'
          ini:
            - key: sftp_extra_args
              section: ssh_connection
              version_added: '2.7'
          cli:
            - name: sftp_extra_args
          default: ''
      ssh_extra_args:
          description: Extra exclusive to the SSH CLI.
          type: string
          vars:
              - name: ansible_ssh_extra_args
          env:
            - name: ANSIBLE_SSH_EXTRA_ARGS
              version_added: '2.7'
          ini:
            - key: ssh_extra_args
              section: ssh_connection
              version_added: '2.7'
          cli:
            - name: ssh_extra_args
          default: ''
      reconnection_retries:
          description:
            - Number of attempts to connect.
            - Ansible retries connections only if it gets an SSH error with a return code of 255.
            - Any errors with return codes other than 255 indicate an issue with program execution.
          default: 0
          type: integer
          env:
            - name: ANSIBLE_SSH_RETRIES
          ini:
            - section: connection
              key: retries
            - section: ssh_connection
              key: retries
          vars:
            - name: ansible_ssh_retries
              version_added: '2.7'
      port:
          description: Remote port to connect to.
          type: int
          ini:
            - section: defaults
              key: remote_port
          env:
            - name: ANSIBLE_REMOTE_PORT
          vars:
            - name: ansible_port
            - name: ansible_ssh_port
          keyword:
            - name: port
      remote_user:
          description:
              - User name with which to login to the remote server, normally set by the remote_user keyword.
              - If no user is supplied, Ansible will let the SSH client binary choose the user as it normally.
          type: string
          ini:
            - section: defaults
              key: remote_user
          env:
            - name: ANSIBLE_REMOTE_USER
          vars:
            - name: ansible_user
            - name: ansible_ssh_user
          cli:
            - name: user
          keyword:
            - name: remote_user
      pipelining:
          env:
            - name: ANSIBLE_PIPELINING
            - name: ANSIBLE_SSH_PIPELINING
          ini:
            - section: defaults
              key: pipelining
            - section: connection
              key: pipelining
            - section: ssh_connection
              key: pipelining
          vars:
            - name: ansible_pipelining
            - name: ansible_ssh_pipelining
      private_key_file:
          description:
              - Path to private key file to use for authentication.
          type: string
          ini:
            - section: defaults
              key: private_key_file
          env:
            - name: ANSIBLE_PRIVATE_KEY_FILE
          vars:
            - name: ansible_private_key_file
            - name: ansible_ssh_private_key_file
          cli:
            - name: private_key_file
              option: '--private-key'
      private_key:
          description:
            - Private key contents in PEM format. Requires the C(SSH_AGENT) configuration to be enabled.
          type: string
          env:
            - name: ANSIBLE_PRIVATE_KEY
          vars:
            - name: ansible_private_key
            - name: ansible_ssh_private_key
          version_added: '2.19'
      private_key_passphrase:
          description:
            - Private key passphrase, dependent on O(private_key).
            - This does NOT have any effect when used with O(private_key_file).
          type: string
          env:
            - name: ANSIBLE_PRIVATE_KEY_PASSPHRASE
          vars:
            - name: ansible_private_key_passphrase
            - name: ansible_ssh_private_key_passphrase
          version_added: '2.19'
      control_path:
        description:
          - This is the location to save SSH's ControlPath sockets, it uses SSH's variable substitution.
          - Since 2.3, if null (default), ansible will generate a unique hash. Use ``%(directory)s`` to indicate where to use the control dir path setting.
          - Before 2.3 it defaulted to ``control_path=%(directory)s/ansible-ssh-%%h-%%p-%%r``.
          - Be aware that this setting is ignored if C(-o ControlPath) is set in ssh args.
        type: string
        env:
          - name: ANSIBLE_SSH_CONTROL_PATH
        ini:
          - key: control_path
            section: ssh_connection
        vars:
          - name: ansible_control_path
            version_added: '2.7'
      control_path_dir:
        default: ~/.ansible/cp
        description:
          - This sets the directory to use for ssh control path if the control path setting is null.
          - Also, provides the ``%(directory)s`` variable for the control path setting.
        type: string
        env:
          - name: ANSIBLE_SSH_CONTROL_PATH_DIR
        ini:
          - section: ssh_connection
            key: control_path_dir
        vars:
          - name: ansible_control_path_dir
            version_added: '2.7'
      sftp_batch_mode:
        default: true
        description:
          - When set to C(True), sftp will be run in batch mode, allowing detection of transfer errors.
          - When set to C(False), sftp will not be run in batch mode, preventing detection of transfer errors.
        env: [{name: ANSIBLE_SFTP_BATCH_MODE}]
        ini:
        - {key: sftp_batch_mode, section: ssh_connection}
        type: bool
        vars:
          - name: ansible_sftp_batch_mode
            version_added: '2.7'
      ssh_transfer_method:
        description: Preferred method to use when transferring files over ssh
        choices:
              sftp: This is the most reliable way to copy things with SSH.
              scp: Deprecated in OpenSSH. For OpenSSH >=9.0 you must add an additional option to enable scp C(scp_extra_args="-O").
              piped: Creates an SSH pipe with C(dd) on either side to copy the data.
              smart: Tries each method in order (sftp > scp > piped), until one succeeds or they all fail.
        default: smart
        type: string
        env: [{name: ANSIBLE_SSH_TRANSFER_METHOD}]
        ini:
            - {key: transfer_method, section: ssh_connection}
        vars:
            - name: ansible_ssh_transfer_method
              version_added: '2.12'
      use_tty:
        version_added: '2.5'
        default: true
        description: add -tt to ssh commands to force tty allocation.
        env: [{name: ANSIBLE_SSH_USETTY}]
        ini:
        - {key: usetty, section: ssh_connection}
        type: bool
        vars:
          - name: ansible_ssh_use_tty
            version_added: '2.7'
      timeout:
        default: 10
        description:
            - This is the default amount of time we will wait while establishing an SSH connection.
            - It also controls how long we can wait to access reading the connection once established (select on the socket).
        env:
            - name: ANSIBLE_TIMEOUT
            - name: ANSIBLE_SSH_TIMEOUT
              version_added: '2.11'
        ini:
            - key: timeout
              section: defaults
            - key: timeout
              section: ssh_connection
              version_added: '2.11'
        vars:
          - name: ansible_ssh_timeout
            version_added: '2.11'
        cli:
          - name: timeout
        type: integer
      pkcs11_provider:
        version_added: '2.12'
        default: ""
        type: string
        description:
          - "PKCS11 SmartCard provider such as opensc, example: /usr/local/lib/opensc-pkcs11.so"
        env: [{name: ANSIBLE_PKCS11_PROVIDER}]
        ini:
          - {key: pkcs11_provider, section: ssh_connection}
        vars:
          - name: ansible_ssh_pkcs11_provider
      verbosity:
        version_added: '2.19'
        default: 0
        type: int
        description:
          - Requested verbosity level for the SSH CLI.
        env: [{name: ANSIBLE_SSH_VERBOSITY}]
        ini:
          - {key: verbosity, section: ssh_connection}
        vars:
          - name: ansible_ssh_verbosity
"""



import collections.abc as c

import argparse

import errno

import contextlib

import fcntl

import hashlib

import io

import json

import os

import pathlib

import pty

import re

import selectors

import shlex

import shutil

import subprocess

import sys

import tempfile

import time

import typing as t

from functools import wraps

from multiprocessing.shared_memory import SharedMemory



from ansible import constants as C

from ansible.errors import (

    AnsibleAuthenticationFailure,

    AnsibleConnectionFailure,

    AnsibleError,

    AnsibleFileNotFound,

)

from ansible.module_utils.common.text.converters import to_bytes, to_native, to_text

from ansible.plugins.connection import ConnectionBase, BUFSIZE

from ansible.plugins.shell.powershell import _replace_stderr_clixml

from ansible.utils.display import Display

from ansible.utils.path import unfrackpath, makedirs_safe

from ansible._internal._ssh import _ssh_agent



try:

    from cryptography.hazmat.primitives import serialization

except ImportError:

    HAS_CRYPTOGRAPHY = False

else:

    HAS_CRYPTOGRAPHY = True





display = Display()



                                                                      

b_NOT_SSH_ERRORS = (b'Traceback (most recent call last):',                                        

                                                                                              

                    b'PHP Parse error:',                                                   

                    b'chmod: invalid mode',                                                

                    b'chmod: A flag or octal number is not correct.',                      

                    )



SSHPASS_AVAILABLE = None

SSH_DEBUG = re.compile(r'^debug\d+: .*')



_HAS_RESOURCE_TRACK = sys.version_info[:2] >= (3, 13)



PKCS11_DEFAULT_PROMPT = 'Enter PIN for '

SSH_ASKPASS_DEFAULT_PROMPT = 'assword'





class AnsibleControlPersistBrokenPipeError(AnsibleError):

    

    pass





def _handle_error(

    remaining_retries: int,

    command: bytes,

    return_tuple: tuple[int, bytes, bytes],

    no_log: bool,

    host: str,

    display: Display = display,

) -> None:



                    

    if command == b'sshpass':

                                                                                                                

        if return_tuple[0] == 5:

            msg = 'Invalid/incorrect username/password. Skipping remaining {0} retries to prevent account lockout:'.format(remaining_retries)

            if remaining_retries <= 0:

                msg = 'Invalid/incorrect password:'

            if no_log:

                msg = '{0} <error censored due to no log>'.format(msg)

            else:

                msg = '{0} {1}'.format(msg, to_native(return_tuple[2]).rstrip())

            raise AnsibleAuthenticationFailure(msg)



                                                                                                 

                                                                                              

                                                                                                 

        elif return_tuple[0] in [1, 2, 3, 4, 6]:

            msg = 'sshpass error:'

            if no_log:

                msg = '{0} <error censored due to no log>'.format(msg)

            else:

                details = to_native(return_tuple[2]).rstrip()

                if "sshpass: invalid option -- 'P'" in details:

                    details = 'Installed sshpass version does not support customized password prompts. '
                              'Upgrade sshpass to use sshpass_prompt, or otherwise switch to ssh keys.'

                    raise AnsibleError('{0} {1}'.format(msg, details))

                msg = '{0} {1}'.format(msg, details)

            raise AnsibleConnectionFailure(msg)



    if return_tuple[0] == 255:

        SSH_ERROR = True

        for signature in b_NOT_SSH_ERRORS:

                                     

            if signature in return_tuple[1] or signature in return_tuple[2]:

                SSH_ERROR = False

                break



        if SSH_ERROR:

            msg = "Failed to connect to the host via ssh:"

            if no_log:

                msg = '{0} <error censored due to no log>'.format(msg)

            else:

                msg = '{0} {1}'.format(msg, to_native(return_tuple[2]).rstrip())

            raise AnsibleConnectionFailure(msg)



                                                                                                        

    if 1 <= return_tuple[0] <= 254:

        msg = u"Failed to connect to the host via ssh:"

        if no_log:

            msg = u'{0} <error censored due to no log>'.format(msg)

        else:

            msg = u'{0} {1}'.format(msg, to_text(return_tuple[2]).rstrip())

        display.vvv(msg, host=host)





def _ssh_retry[**P](

    func: c.Callable[t.Concatenate[Connection, P], tuple[int, bytes, bytes]],

) -> c.Callable[t.Concatenate[Connection, P], tuple[int, bytes, bytes]]:

    

    @wraps(func)

    def wrapped(self: Connection, *args: P.args, **kwargs: P.kwargs) -> tuple[int, bytes, bytes]:

        remaining_tries = int(self.get_option('reconnection_retries')) + 1

        cmd_summary = u"%s..." % to_text(args[0])

        conn_password = self.get_option('password') or self._play_context.password

        is_sshpass = self.get_option('password_mechanism') == 'sshpass'

        for attempt in range(remaining_tries):

            cmd = t.cast(list[bytes], args[0])

            if attempt != 0 and is_sshpass and conn_password and isinstance(cmd, list):

                                                                                              

                self.sshpass_pipe = os.pipe()

                cmd[1] = b'-d' + to_bytes(self.sshpass_pipe[0], nonstring='simplerepr', errors='surrogate_or_strict')



            try:

                try:

                    return_tuple = func(self, *args, **kwargs)

                                                      

                    if self._play_context.no_log:

                        display.vvv(u'rc=%s, stdout and stderr censored due to no log' % return_tuple[0], host=self.host)

                    else:

                        display.vvv(str(return_tuple), host=self.host)

                                 

                                                        

                                                                        

                except (AnsibleControlPersistBrokenPipeError):

                                                                                                

                    cmd = t.cast(list[bytes], args[0])

                    if is_sshpass and conn_password and isinstance(cmd, list):

                                                                                                      

                        self.sshpass_pipe = os.pipe()

                        cmd[1] = b'-d' + to_bytes(self.sshpass_pipe[0], nonstring='simplerepr', errors='surrogate_or_strict')

                    display.vvv(u"RETRYING BECAUSE OF CONTROLPERSIST BROKEN PIPE")

                    return_tuple = func(self, *args, **kwargs)



                remaining_retries = remaining_tries - attempt - 1

                _handle_error(remaining_retries, cmd[0], return_tuple, self._play_context.no_log, self.host)



                break



                                                         

            except AnsibleAuthenticationFailure:

                                                                                                                     

                raise



            except (AnsibleConnectionFailure, Exception) as e:



                if attempt == remaining_tries - 1:

                    raise

                else:

                    pause = 2 ** attempt - 1

                    if pause > 30:

                        pause = 30



                    if isinstance(e, AnsibleConnectionFailure):

                        msg = u"ssh_retry: attempt: %d, ssh return code is 255. cmd (%s), pausing for %d seconds" % (attempt + 1, cmd_summary, pause)

                    else:

                        msg = (u"ssh_retry: attempt: %d, caught exception(%s) from cmd (%s), "

                               u"pausing for %d seconds" % (attempt + 1, to_text(e), cmd_summary, pause))



                    display.vv(msg, host=self.host)



                    time.sleep(pause)

                    continue



        return return_tuple

    return wrapped





def _clean_shm(func):

    def inner(self, *args, **kwargs):

        try:

            ret = func(self, *args, **kwargs)

        finally:

            if self.shm:

                self.shm.close()

                with contextlib.suppress(FileNotFoundError):

                    self.shm.unlink()

                    if not _HAS_RESOURCE_TRACK:

                                                                                                                         

                                                                                                                           

                                                                                  

                        SharedMemory(name=self.shm.name, create=True, size=1).unlink()

        return ret

    return inner





class Connection(ConnectionBase):

    



    transport = 'ssh'

    has_pipelining = True



    def __init__(self, *args: t.Any, **kwargs: t.Any) -> None:

        super(Connection, self).__init__(*args, **kwargs)



                                                                                         

        self.host = self._play_context.remote_addr

        self.port = self._play_context.port

        self.user = self._play_context.remote_user

        self.control_path: str | None = None

        self.control_path_dir: str | None = None

        self.shm: SharedMemory | None = None

        self.sshpass_pipe: tuple[int, int] | None = None



                                                                            

                                                                              

                 

        if getattr(self._shell, "_IS_WINDOWS", False):

            self.has_native_async = True

            self.always_pipeline_modules = True

            self.module_implementation_preferences = ('.ps1', '.exe', '')

            self.allow_executable = False



                                                                                      

        self._tty_parser = argparse.ArgumentParser()

        self._tty_parser.add_argument('-t', action='count')

        self._tty_parser.add_argument('-o', action='append')



        self._populated_agent: pathlib.Path | None = None



                                                                              

                                                                             

                      



    def _connect(self) -> Connection:

        return self



    @staticmethod

    def _create_control_path(

        host: str | None,

        port: int | None,

        user: str | None,

        connection: ConnectionBase | None = None,

        pid: int | None = None,

    ) -> str:

        

        pstring = '%s-%s-%s' % (host, port, user)

        if connection:

            pstring += '-%s' % connection

        if pid:

            pstring += '-%s' % to_text(pid)

        m = hashlib.sha1()

        m.update(to_bytes(pstring))

        digest = m.hexdigest()

        cpath = '%(directory)s/' + digest[:10]

        return cpath



    @staticmethod

    def _sshpass_available() -> bool:

        global SSHPASS_AVAILABLE



                                                                        



        if SSHPASS_AVAILABLE is None:

            SSHPASS_AVAILABLE = shutil.which('sshpass') is not None



        return SSHPASS_AVAILABLE



    @staticmethod

    def _persistence_controls(b_command: list[bytes]) -> tuple[bool, bool]:

        



        controlpersist = False

        controlpath = False



        for b_arg in (a.lower() for a in b_command):

            if b'controlpersist' in b_arg:

                controlpersist = True

            elif b'controlpath' in b_arg:

                controlpath = True



        return controlpersist, controlpath



    def _add_args(self, b_command: list[bytes], b_args: t.Iterable[bytes], explanation: str) -> None:

        

        display.vvvvv(u'SSH: %s: (%s)' % (explanation, ')('.join(to_text(a) for a in b_args)), host=self.host)

        b_command += b_args



    def _populate_agent(self) -> pathlib.Path:

        

        if self._populated_agent:

            return self._populated_agent



        if (auth_sock := C.config.get_config_value('SSH_AGENT')) == 'none':

            raise AnsibleError('Cannot utilize private_key with SSH_AGENT disabled')



        key_data = self.get_option('private_key')

        passphrase = self.get_option('private_key_passphrase')



        private_key, public_key, fingerprint = _ssh_agent.key_data_into_crypto_objects(

            to_bytes(key_data),

            to_bytes(passphrase) if passphrase else None,

        )



        with _ssh_agent.SshAgentClient(auth_sock) as client:

            if public_key not in client:

                display.vvv(f'SSH: SSH_AGENT adding {fingerprint} to agent', host=self.host)

                client.add(

                    private_key,

                    f'[added by ansible: PID={os.getpid()}, UID={os.getuid()}, EUID={os.geteuid()}, TIME={time.time()}]',

                    C.config.get_config_value('SSH_AGENT_KEY_LIFETIME'),

                )

            else:

                display.vvv(f'SSH: SSH_AGENT {fingerprint} exists in agent', host=self.host)

                                                                       

                                                                      

                                                               

        pubkey_path = self._populated_agent = pathlib.Path(C.DEFAULT_LOCAL_TMP).joinpath(

            fingerprint.replace('/', '-') + '.pub'

        )

        if os.path.exists(pubkey_path):

            return pubkey_path



        with tempfile.NamedTemporaryFile(dir=C.DEFAULT_LOCAL_TMP, delete=False) as f:

            f.write(public_key.public_bytes(

                encoding=serialization.Encoding.OpenSSH,

                format=serialization.PublicFormat.OpenSSH

            ))

                                                                                            

        os.rename(f.name, pubkey_path)

        os.chmod(pubkey_path, mode=0o400)



        return self._populated_agent



    def _build_command(self, binary: str, subsystem: str, *other_args: bytes | str) -> list[bytes]:

        



        b_command = []

        conn_password = self.get_option('password') or self._play_context.password

        pkcs11_provider = self.get_option("pkcs11_provider")

        password_mechanism = self.get_option('password_mechanism')



         

                                      

         



                                                                                            

                                        

        if password_mechanism == 'sshpass' and (conn_password or pkcs11_provider):

            if not self._sshpass_available():

                raise AnsibleError("to use the password_mechanism=sshpass, you must install the sshpass program")

            if not conn_password and pkcs11_provider:

                raise AnsibleError("to use pkcs11_provider you must specify a password/pin")



            self.sshpass_pipe = os.pipe()

            b_command += [b'sshpass', b'-d' + to_bytes(self.sshpass_pipe[0], nonstring='simplerepr', errors='surrogate_or_strict')]



            password_prompt = self.get_option('sshpass_prompt')

            if not password_prompt and pkcs11_provider:

                                                                                            

                password_prompt = PKCS11_DEFAULT_PROMPT



            if password_prompt:

                b_command += [b'-P', to_bytes(password_prompt, errors='surrogate_or_strict')]



        b_command += [to_bytes(binary, errors='surrogate_or_strict')]



         

                                                                

         



                                                                     

        if conn_password and pkcs11_provider:

            self._add_args(b_command,

                           (b"-o", b"KbdInteractiveAuthentication=no",

                            b"-o", b"PreferredAuthentications=publickey",

                            b"-o", b"PasswordAuthentication=no",

                            b'-o', to_bytes(u'PKCS11Provider=%s' % pkcs11_provider)),

                           u'Enable pkcs11')



                                                                                

                                                                             

                                                                              

                                                             

        b_args: t.Iterable[bytes]

        if subsystem == 'sftp' and self.get_option('sftp_batch_mode'):

            if conn_password:

                b_args = [b'-o', b'BatchMode=no']

                self._add_args(b_command, b_args, u'disable batch mode for password auth')

            b_command += [b'-b', b'-']



        if (verbosity := self.get_option('verbosity')) > 0:

            b_command.append(b'-' + (b'v' * verbosity))



                               

        ssh_args = self.get_option('ssh_args')

        if ssh_args:

            b_args = [to_bytes(a, errors='surrogate_or_strict') for a in

                      self._split_ssh_args(ssh_args)]

            self._add_args(b_command, b_args, u"ansible.cfg set ssh_args")



                                                                                                   

        if self.get_option('host_key_checking') is False:

            b_args = (b"-o", b"StrictHostKeyChecking=no")

            self._add_args(b_command, b_args, u"ANSIBLE_HOST_KEY_CHECKING/host_key_checking disabled")



        self.port = self.get_option('port')

        if self.port is not None:

            b_args = (b"-o", b"Port=" + to_bytes(self.port, nonstring='simplerepr', errors='surrogate_or_strict'))

            self._add_args(b_command, b_args, u"ANSIBLE_REMOTE_PORT/remote_port/ansible_port set")



        if self.get_option('private_key'):

            try:

                key = self._populate_agent()

            except Exception as e:

                raise AnsibleAuthenticationFailure('Failed to add configured private key into ssh-agent.') from e

            b_args = (b'-o', b'IdentitiesOnly=yes', b'-o', to_bytes(f'IdentityFile="{key}"', errors='surrogate_or_strict'))

            self._add_args(b_command, b_args, "ANSIBLE_PRIVATE_KEY/private_key set")

        elif key := self.get_option('private_key_file'):

            b_args = (b"-o", b'IdentityFile="' + to_bytes(os.path.expanduser(key), errors='surrogate_or_strict') + b'"')

            self._add_args(b_command, b_args, u"ANSIBLE_PRIVATE_KEY_FILE/private_key_file/ansible_ssh_private_key_file set")



        if not conn_password:

            self._add_args(

                b_command, (

                    b"-o", b"KbdInteractiveAuthentication=no",

                    b"-o", b"PreferredAuthentications=gssapi-with-mic,gssapi-keyex,hostbased,publickey",

                    b"-o", b"PasswordAuthentication=no"

                ),

                u"ansible_password/ansible_ssh_password not set"

            )



        self.user = self.get_option('remote_user')

        if self.user:

            self._add_args(

                b_command,

                (b"-o", b'User="%s"' % to_bytes(self.user, errors='surrogate_or_strict')),

                u"ANSIBLE_REMOTE_USER/remote_user/ansible_user/user/-u set"

            )



        timeout = self.get_option('timeout')

        self._add_args(

            b_command,

            (b"-o", b"ConnectTimeout=" + to_bytes(timeout, errors='surrogate_or_strict', nonstring='simplerepr')),

            u"ANSIBLE_TIMEOUT/timeout set"

        )



                                                                             

                                                                             



        for opt in (u'ssh_common_args', u'{0}_extra_args'.format(subsystem)):

            attr = self.get_option(opt)

            if attr is not None:

                b_args = [to_bytes(a, errors='surrogate_or_strict') for a in self._split_ssh_args(attr)]

                self._add_args(b_command, b_args, u"Set %s" % opt)



                                                                                

                           



        controlpersist, controlpath = self._persistence_controls(b_command)



        if controlpersist:

            self._persistent = True



            if not controlpath:

                self.control_path_dir = self.get_option('control_path_dir')

                cpdir = unfrackpath(self.control_path_dir)

                b_cpdir = to_bytes(cpdir, errors='surrogate_or_strict')



                                                           

                makedirs_safe(b_cpdir, 0o700)

                if not os.access(b_cpdir, os.W_OK):

                    raise AnsibleError("Cannot write to ControlPath %s" % to_native(cpdir))



                self.control_path = self.get_option('control_path')

                if not self.control_path:

                    self.control_path = self._create_control_path(

                        self.host,

                        self.port,

                        self.user

                    )

                b_args = (b"-o", b'ControlPath="%s"' % to_bytes(self.control_path % dict(directory=cpdir), errors='surrogate_or_strict'))

                self._add_args(b_command, b_args, u"found only ControlPersist; added ControlPath")



        if password_mechanism == "ssh_askpass":

            self._add_args(

                b_command,

                (b"-o", b"NumberOfPasswordPrompts=1"),

                "Restrict number of password prompts in case incorrect password is provided.",

            )



                                                     

        if other_args:

            b_command += [to_bytes(a) for a in other_args]



        return b_command



    def _send_initial_data(self, fh: io.IOBase, in_data: bytes, ssh_process: subprocess.Popen) -> None:

        



        display.debug(u'Sending initial data')



        try:

            fh.write(to_bytes(in_data))

            fh.close()

        except OSError as ex:

                                                                                                    

                                                                                   

            time.sleep(0.001)

            ssh_process.poll()

            if getattr(ssh_process, 'returncode', None) is None:

                raise AnsibleConnectionFailure(f'Data could not be sent to remote host {self.host!r}. Make sure this host can be reached over SSH.') from ex



        display.debug(u'Sent initial data (%d bytes)' % len(in_data))



                                                  

    @staticmethod

    def _terminate_process(p: subprocess.Popen) -> None:

        

        try:

            p.terminate()

        except OSError:

            pass



                                                                                  

                 

    def _examine_output(self, source: str, state: str, b_chunk: bytes, sudoable: bool) -> tuple[bytes, bytes]:

        



        output = []

        for b_line in b_chunk.splitlines(True):

            display_line = to_text(b_line).rstrip('\r\n')

            suppress_output = False



                                                                                                         

            if SSH_DEBUG.match(display_line):

                                                                         

                pass

            elif self.become.expect_prompt() and self.become.check_password_prompt(b_line):

                display.debug(u"become_prompt: (source=%s, state=%s): '%s'" % (source, state, display_line))

                self._flags['become_prompt'] = True

                suppress_output = True

            elif self.become.success and self.become.check_success(b_line):

                display.debug(u"become_success: (source=%s, state=%s): '%s'" % (source, state, display_line))

                self._flags['become_success'] = True

                suppress_output = True

            elif sudoable and self.become.check_incorrect_password(b_line):

                display.debug(u"become_error: (source=%s, state=%s): '%s'" % (source, state, display_line))

                self._flags['become_error'] = True

            elif sudoable and self.become.check_missing_password(b_line):

                display.debug(u"become_nopasswd_error: (source=%s, state=%s): '%s'" % (source, state, display_line))

                self._flags['become_nopasswd_error'] = True



            if not suppress_output:

                output.append(b_line)



                                                                                

                                                                                

                                                                              

                     



        remainder = b''

        if output and not output[-1].endswith(b'\n'):

            remainder = output[-1]

            output = output[:-1]



        return b''.join(output), remainder



    def _init_shm(self) -> dict[str, t.Any]:

        env = os.environ.copy()

        popen_kwargs: dict[str, t.Any] = {}



        if self.get_option('password_mechanism') != 'ssh_askpass':

            return popen_kwargs



        conn_password = self.get_option('password') or self._play_context.password

        pkcs11_provider = self.get_option("pkcs11_provider")

        if not conn_password and pkcs11_provider:

            raise AnsibleError("to use pkcs11_provider you must specify a password/pin")



        if not conn_password:

            return popen_kwargs



        kwargs = {}

        if _HAS_RESOURCE_TRACK:

                                                                                                              

            kwargs['track'] = False

        self.shm = shm = SharedMemory(create=True, size=16384, **kwargs)                          



        sshpass_prompt = self.get_option('sshpass_prompt')

        if not sshpass_prompt and pkcs11_provider:

            sshpass_prompt = PKCS11_DEFAULT_PROMPT

        elif not sshpass_prompt:

            sshpass_prompt = SSH_ASKPASS_DEFAULT_PROMPT



        data = json.dumps({

            'password': conn_password,

            'prompt': sshpass_prompt,

        }).encode('utf-8')

        shm.buf[:len(data)] = bytearray(data)

        shm.close()



        env['_ANSIBLE_SSH_ASKPASS_SHM'] = str(self.shm.name)

        adhoc = pathlib.Path(sys.argv[0]).with_name('ansible')

        env['SSH_ASKPASS'] = str(adhoc) if adhoc.is_file() else 'ansible'



                                                                                                                  

        env['SSH_ASKPASS_REQUIRE'] = 'force'

        if not env.get('DISPLAY'):

                                                                          

            env['DISPLAY'] = '-'



        popen_kwargs['env'] = env

                                                                                                                 

        popen_kwargs['start_new_session'] = True



        return popen_kwargs



    @_clean_shm

    def _bare_run(self, cmd: list[bytes], in_data: bytes | None, sudoable: bool = True, checkrc: bool = True) -> tuple[int, bytes, bytes]:

        



                                                                                                                 

        display_cmd = u' '.join(shlex.quote(to_text(c)) for c in cmd)

        display.vvv(u'SSH: EXEC {0}'.format(display_cmd), host=self.host)



        conn_password = self.get_option('password') or self._play_context.password

        password_mechanism = self.get_option('password_mechanism')



                                                                                

                                                                              

                                                                             

                    



        p = None



        if isinstance(cmd, (str, bytes)):

            cmd = to_bytes(cmd)

        else:

            cmd = list(map(to_bytes, cmd))



        popen_kwargs = self._init_shm()



        if self.sshpass_pipe:

            popen_kwargs['pass_fds'] = self.sshpass_pipe



        if not in_data:

            try:

                                                                           

                master, slave = pty.openpty()

                p = subprocess.Popen(cmd, stdin=slave, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **popen_kwargs)

                stdin = os.fdopen(master, 'wb', 0)

                os.close(slave)

            except OSError:

                p = None



        if not p:

            try:

                p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,

                                     stderr=subprocess.PIPE, **popen_kwargs)

                stdin = p.stdin                                                                                    

            except OSError as ex:

                raise AnsibleError('Unable to execute ssh command line on a controller.') from ex



        if password_mechanism == 'sshpass' and conn_password:

            os.close(self.sshpass_pipe[0])

            try:

                os.write(self.sshpass_pipe[1], to_bytes(conn_password) + b'\n')

            except OSError as e:

                                                                              

                if e.errno != errno.EPIPE or p.poll() is None:

                    raise

            os.close(self.sshpass_pipe[1])



         

                           

         



                                                                             

                                                                             

                                                                    



        states = [

            'awaiting_prompt', 'awaiting_escalation', 'ready_to_send', 'awaiting_exit'

        ]



                                                                              

                                                                               

                                                                                 



        state = states.index('ready_to_send')

        if to_bytes(self.get_option('ssh_executable')) in cmd and sudoable:

            prompt = getattr(self.become, 'prompt', None)

            if prompt:

                                                                            

                                             

                state = states.index('awaiting_prompt')

                display.debug(u'Initial state: %s: %s' % (states[state], to_text(prompt)))

            elif self.become and self.become.success:

                                                                               

                                                                         

                state = states.index('awaiting_escalation')

                display.debug(u'Initial state: %s: %s' % (states[state], to_text(self.become.success)))



                                                                              

                                                                             

                                                                             

                                                                              

                                                                     



        b_stdout = b_stderr = b''

        b_tmp_stdout = b_tmp_stderr = b''



        self._flags = dict(

            become_prompt=False, become_success=False,

            become_error=False, become_nopasswd_error=False

        )



                                                                             

                                                                          

                               

        timeout = 2 + self.get_option('timeout')

        for fd in (p.stdout, p.stderr):

            fcntl.fcntl(fd, fcntl.F_SETFL, fcntl.fcntl(fd, fcntl.F_GETFL) | os.O_NONBLOCK)



                                                                  

                                                                             

        selector = selectors.DefaultSelector()

        selector.register(p.stdout, selectors.EVENT_READ)

        selector.register(p.stderr, selectors.EVENT_READ)



                                                                            

                                 

        if states[state] == 'ready_to_send' and in_data:

            self._send_initial_data(stdin, in_data, p)

            state += 1



        try:

            while True:

                poll = p.poll()

                events = selector.select(timeout)



                                                                               



                if not events:

                                  

                    if state <= states.index('awaiting_escalation'):

                                                                                   

                                                                                    

                        if poll is not None:

                            break

                        self._terminate_process(p)

                        raise AnsibleConnectionFailure('Timeout (%ds) waiting for privilege escalation prompt: %s' % (timeout, to_native(b_stdout)))



                    display.vvvvv(f'SSH: Timeout ({timeout}s) waiting for the output', host=self.host)



                                                                                  

                                                            



                for key, event in events:

                    if key.fileobj == p.stdout:

                        b_chunk = p.stdout.read()

                        if b_chunk == b'':

                                                                      

                            selector.unregister(p.stdout)

                                                                                            

                                                                                            

                                                                                          

                                                                                         

                                                                                            

                                                                                           

                                                                                        

                            timeout = 1

                        b_tmp_stdout += b_chunk

                        display.debug(u"stdout chunk (state=%s):\n>>>%s<<<\n" % (state, to_text(b_chunk)))

                    elif key.fileobj == p.stderr:

                        b_chunk = p.stderr.read()

                        if b_chunk == b'':

                                                                      

                            selector.unregister(p.stderr)

                        b_tmp_stderr += b_chunk

                        display.debug("stderr chunk (state=%s):\n>>>%s<<<\n" % (state, to_text(b_chunk)))



                                                                                 

                                                                                   

                                                                             



                if state < states.index('ready_to_send'):

                    if b_tmp_stdout:

                        b_output, b_unprocessed = self._examine_output('stdout', states[state], b_tmp_stdout, sudoable)

                        b_stdout += b_output

                        b_tmp_stdout = b_unprocessed



                    if b_tmp_stderr:

                        b_output, b_unprocessed = self._examine_output('stderr', states[state], b_tmp_stderr, sudoable)

                        b_stderr += b_output

                        b_tmp_stderr = b_unprocessed

                else:

                    b_stdout += b_tmp_stdout

                    b_stderr += b_tmp_stderr

                    b_tmp_stdout = b_tmp_stderr = b''



                                                                                

                                                                              

                                                                        



                if states[state] == 'awaiting_prompt':

                    if self._flags['become_prompt']:

                        display.debug(u'Sending become_password in response to prompt')

                        become_pass = self.become.get_option('become_pass', playcontext=self._play_context)

                        stdin.write(to_bytes(become_pass, errors='surrogate_or_strict') + b'\n')

                                                                                             

                                                                    

                        stdin.flush()

                        self._flags['become_prompt'] = False

                        state += 1

                    elif self._flags['become_success']:

                        state += 1



                                                                                 

                                                                       



                if states[state] == 'awaiting_escalation':

                    if self._flags['become_success']:

                        display.vvv(u'Escalation succeeded', host=self.host)

                        self._flags['become_success'] = False

                        state += 1

                    elif self._flags['become_error']:

                        display.vvv(u'Escalation failed', host=self.host)

                        self._terminate_process(p)

                        self._flags['become_error'] = False

                        raise AnsibleError('Incorrect %s password' % self.become.name)

                    elif self._flags['become_nopasswd_error']:

                        display.vvv(u'Escalation requires password', host=self.host)

                        self._terminate_process(p)

                        self._flags['become_nopasswd_error'] = False

                        raise AnsibleError('Missing %s password' % self.become.name)

                    elif self._flags['become_prompt']:

                                                                                  

                                                   

                        display.vvv(u'Escalation prompt repeated', host=self.host)

                        self._terminate_process(p)

                        self._flags['become_prompt'] = False

                        raise AnsibleError('Incorrect %s password' % self.become.name)



                                                                                   

                                                                                 

                             



                if states[state] == 'ready_to_send':

                    if in_data:

                        self._send_initial_data(stdin, in_data, p)

                    state += 1



                                                                                   

                                                                          



                if poll is not None:

                    if not selector.get_map() or not events:

                        break

                                                                                

                                                                              

                                                                           

                    timeout = 0

                    continue



                                                                                    

                                                                             

                                                                



                elif not selector.get_map():

                    p.wait()

                    break



                                                                        

        finally:

            selector.close()

                                                                             

                                                                               

            stdin.close()

            p.stdout.close()

            p.stderr.close()



        conn_password = self.get_option('password') or self._play_context.password

        hostkey_fail = any((

            (cmd[0] == b"sshpass" and p.returncode == 6),

            b"read_passphrase: can't open /dev/tty" in b_stderr,

            b"Host key verification failed" in b_stderr,

        ))

        if password_mechanism and self.get_option('host_key_checking') and conn_password and hostkey_fail:

            raise AnsibleError('Using a SSH password instead of a key is not possible because Host Key checking is enabled. '

                               'Please add this host\'s fingerprint to your known_hosts file to manage this host.')



        controlpersisterror = b'Bad configuration option: ControlPersist' in b_stderr or b'unknown configuration option: ControlPersist' in b_stderr

        if p.returncode != 0 and controlpersisterror:

            raise AnsibleError('using -c ssh on certain older ssh versions may not support ControlPersist, set ANSIBLE_SSH_ARGS="" '

                               '(or ssh_args in [ssh_connection] section of the config file) before running again')



                                                                                           

                                                                         

        controlpersist_broken_pipe = b'mux_client_hello_exchange: write packet: Broken pipe' in b_stderr

        if p.returncode == 255:



            additional = to_native(b_stderr)

            if controlpersist_broken_pipe:

                raise AnsibleControlPersistBrokenPipeError('Data could not be sent because of ControlPersist broken pipe: %s' % additional)



            elif in_data and checkrc:

                raise AnsibleConnectionFailure('Data could not be sent to remote host "%s". Make sure this host can be reached over ssh: %s'

                                               % (self.host, additional))



        return (p.returncode, b_stdout, b_stderr)



    @_ssh_retry

    def _run(self, cmd: list[bytes], in_data: bytes | None, sudoable: bool = True, checkrc: bool = True) -> tuple[int, bytes, bytes]:

        

        return self._bare_run(cmd, in_data, sudoable=sudoable, checkrc=checkrc)



    @_ssh_retry

    def _file_transport_command(self, in_path: str, out_path: str, sftp_action: str) -> tuple[int, bytes, bytes]:

                                                                      

                                                           

        host = '[%s]' % self.host



        smart_methods = ['sftp', 'scp', 'piped']



                                                                       

        if getattr(self._shell, "_IS_WINDOWS", False):

            smart_methods.remove('piped')



                                 

        methods = []



                                               

        ssh_transfer_method = self.get_option('ssh_transfer_method')



        if ssh_transfer_method == 'smart':

            methods = smart_methods

        else:

            methods = [ssh_transfer_method]



        for method in methods:

            returncode = stdout = stderr = None

            if method == 'sftp':

                cmd = self._build_command(self.get_option('sftp_executable'), 'sftp', to_bytes(host))

                in_data = u"{0} {1} {2}\n".format(sftp_action, shlex.quote(in_path), shlex.quote(out_path))

                in_data = to_bytes(in_data, nonstring='passthru')

                (returncode, stdout, stderr) = self._bare_run(cmd, in_data, checkrc=False)

            elif method == 'scp':

                scp = self.get_option('scp_executable')



                if sftp_action == 'get':

                    cmd = self._build_command(scp, 'scp', u'{0}:{1}'.format(host, self._shell.quote(in_path)), out_path)

                else:

                    cmd = self._build_command(scp, 'scp', in_path, u'{0}:{1}'.format(host, self._shell.quote(out_path)))

                in_data = None

                (returncode, stdout, stderr) = self._bare_run(cmd, in_data, checkrc=False)

            elif method == 'piped':

                if sftp_action == 'get':

                                                                             

                                                                                  

                    (returncode, stdout, stderr) = self.exec_command('dd if=%s bs=%s' % (self._shell.quote(in_path), BUFSIZE), sudoable=False)

                    with open(to_bytes(out_path, errors='surrogate_or_strict'), 'wb+') as out_file:

                        out_file.write(stdout)

                else:

                    with open(to_bytes(in_path, errors='surrogate_or_strict'), 'rb') as f:

                        in_data = to_bytes(f.read(), nonstring='passthru')

                    if not in_data:

                        count = ' count=0'

                    else:

                        count = ''

                    (returncode, stdout, stderr) = self.exec_command('dd of=%s bs=%s%s' % (out_path, BUFSIZE, count), in_data=in_data, sudoable=False)



                                                                         

            if returncode == 0:

                return (returncode, stdout, stderr)

            else:

                                                                                   

                if len(methods) > 1:

                    display.warning(u'%s transfer mechanism failed on %s. Use ANSIBLE_DEBUG=1 to see detailed information' % (method, host))

                    display.debug(u'%s' % to_text(stdout))

                    display.debug(u'%s' % to_text(stderr))



        if returncode == 255:

            raise AnsibleConnectionFailure("Failed to connect to the host via %s: %s" % (method, to_native(stderr)))

        else:

            raise AnsibleError("failed to transfer file to %s %s:\n%s\n%s" %

                               (to_native(in_path), to_native(out_path), to_native(stdout), to_native(stderr)))



    def _escape_win_path(self, path: str) -> str:

        

                                                           

        prefix = ""

        if re.match(r'^\w{1}:', path):

            prefix = "/"



                                

        return "%s%s" % (prefix, path.replace("\\", "/"))



     

                         

     

    def exec_command(self, cmd: str, in_data: bytes | None = None, sudoable: bool = True) -> tuple[int, bytes, bytes]:

        



        super(Connection, self).exec_command(cmd, in_data=in_data, sudoable=sudoable)



        self.host = self.get_option('host') or self._play_context.remote_addr



        display.vvv(u"ESTABLISH SSH CONNECTION FOR USER: {0}".format(self.user), host=self.host)



        if getattr(self._shell, "_IS_WINDOWS", False):

                                                                            

                                                                           

                                        

            sudoable = False



                                                                            

                                                                          

                                                                             

                                                                              



        ssh_executable = self.get_option('ssh_executable')



                                                                             

                                                    

        use_tty = self.get_option('use_tty')



        args: tuple[str, ...]

        if not in_data and sudoable and use_tty:

            args = ('-tt', self.host, cmd)

        else:

            args = (self.host, cmd)



        cmd = self._build_command(ssh_executable, 'ssh', *args)

        (returncode, stdout, stderr) = self._run(cmd, in_data, sudoable=sudoable)



                                                                           

        if getattr(self._shell, "_IS_WINDOWS", False):

            stderr = _replace_stderr_clixml(stderr)



        return (returncode, stdout, stderr)



    def put_file(self, in_path: str, out_path: str) -> tuple[int, bytes, bytes]:                                                               

        



        super(Connection, self).put_file(in_path, out_path)



        self.host = self.get_option('host') or self._play_context.remote_addr



        display.vvv(u"PUT {0} TO {1}".format(in_path, out_path), host=self.host)

        if not os.path.exists(to_bytes(in_path, errors='surrogate_or_strict')):

            raise AnsibleFileNotFound("file or module does not exist: {0}".format(to_native(in_path)))



        if getattr(self._shell, "_IS_WINDOWS", False):

            out_path = self._escape_win_path(out_path)



        return self._file_transport_command(in_path, out_path, 'put')



    def fetch_file(self, in_path: str, out_path: str) -> tuple[int, bytes, bytes]:                                                               

        



        super(Connection, self).fetch_file(in_path, out_path)



        self.host = self.get_option('host') or self._play_context.remote_addr



        display.vvv(u"FETCH {0} TO {1}".format(in_path, out_path), host=self.host)



                                         

        if getattr(self._shell, "_IS_WINDOWS", False):

            in_path = self._escape_win_path(in_path)



        return self._file_transport_command(in_path, out_path, 'get')



    def reset(self) -> None:



        run_reset = False

        self.host = self.get_option('host') or self._play_context.remote_addr



                                                                                                   

                                                                                                                  

                                      

        cmd = self._build_command(self.get_option('ssh_executable'), 'ssh', '-O', 'check', self.host)

        display.vvv(u'sending connection check: %s' % to_text(cmd), host=self.host)

        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        stdout, stderr = p.communicate()

        status_code = p.wait()

        if status_code != 0:

            display.vvv(u"No connection to reset: %s" % to_text(stderr), host=self.host)

        else:

            run_reset = True



        if run_reset:

            cmd = self._build_command(self.get_option('ssh_executable'), 'ssh', '-O', 'stop', self.host)

            display.vvv(u'sending connection stop: %s' % to_text(cmd), host=self.host)

            p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            stdout, stderr = p.communicate()

            status_code = p.wait()

            if status_code != 0:

                display.warning(u"Failed to reset connection:%s" % to_text(stderr))



        self.close()



    def close(self) -> None:

        self._connected = False



    @property

    def has_tty(self):

        return self._is_tty_requested()



    def _is_tty_requested(self):



                                                                                                 

        opts = []

        for opt in ('ssh_args', 'ssh_common_args', 'ssh_extra_args'):

            attr = self.get_option(opt)

            if attr is not None:

                opts.extend(self._split_ssh_args(attr))



        args, dummy = self._tty_parser.parse_known_args(opts)



        if args.t:

            return True



        for arg in args.o or []:

            if '=' in arg:

                val = arg.split('=', 1)

            else:

                val = arg.split(maxsplit=1)



            if val[0].lower().strip() == 'requesttty':

                if val[1].lower().strip() in ('yes', 'force'):

                    return True



        return False



    def is_pipelining_enabled(self, wrap_async=False):

        



        if self._is_tty_requested():

            return False

        else:

            return super(Connection, self).is_pipelining_enabled(wrap_async)

