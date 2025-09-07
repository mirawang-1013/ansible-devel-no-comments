                                                    

                                    

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
    author: Ansible Core Team
    name: winrm
    short_description: Run tasks over Microsoft's WinRM
    description:
        - Run commands or put/fetch on a target via WinRM
        - This plugin allows extra arguments to be passed that are supported by the protocol but not explicitly defined here.
          They should take the form of variables declared with the following pattern C(ansible_winrm_<option>).
    version_added: "2.0"
    extends_documentation_fragment:
        - connection_pipelining
    requirements:
        - pywinrm (python library)
    options:
      # figure out more elegant 'delegation'
      remote_addr:
        description:
            - Address of the windows machine
        default: inventory_hostname
        vars:
            - name: inventory_hostname
            - name: ansible_host
            - name: ansible_winrm_host
        type: str
      remote_user:
        description:
            - The user to log in as to the Windows machine
        vars:
            - name: ansible_user
            - name: ansible_winrm_user
        keyword:
            - name: remote_user
        type: str
      remote_password:
        description: Authentication password for the O(remote_user). Can be supplied as CLI option.
        vars:
            - name: ansible_password
            - name: ansible_winrm_pass
            - name: ansible_winrm_password
        type: str
        aliases:
        - password  # Needed for --ask-pass to come through on delegation
      port:
        description:
            - port for winrm to connect on remote target
            - The default is the https (5986) port, if using http it should be 5985
        vars:
          - name: ansible_port
          - name: ansible_winrm_port
        default: 5986
        keyword:
            - name: port
        type: integer
      scheme:
        description:
            - URI scheme to use
            - If not set, then will default to V(https) or V(http) if O(port) is
              V(5985).
        choices: [http, https]
        vars:
          - name: ansible_winrm_scheme
        type: str
      path:
        description: URI path to connect to
        default: '/wsman'
        vars:
          - name: ansible_winrm_path
        type: str
      transport:
        description:
           - List of winrm transports to attempt to use (ssl, plaintext, kerberos, etc)
           - If None (the default) the plugin will try to automatically guess the correct list
           - The choices available depend on your version of pywinrm
        type: list
        elements: string
        vars:
          - name: ansible_winrm_transport
      kerberos_command:
        description: kerberos command to use to request a authentication ticket
        default: kinit
        vars:
          - name: ansible_winrm_kinit_cmd
        type: str
      kinit_args:
        description:
        - Extra arguments to pass to C(kinit) when getting the Kerberos authentication ticket.
        - By default no extra arguments are passed into C(kinit) unless I(ansible_winrm_kerberos_delegation) is also
          set. In that case C(-f) is added to the C(kinit) args so a forwardable ticket is retrieved.
        - If set, the args will overwrite any existing defaults for C(kinit), including C(-f) for a delegated ticket.
        type: str
        vars:
          - name: ansible_winrm_kinit_args
        version_added: '2.11'
      kinit_env_vars:
        description:
        - A list of environment variables to pass through to C(kinit) when getting the Kerberos authentication ticket.
        - By default no environment variables are passed through and C(kinit) is run with a blank slate.
        - The environment variable C(KRB5CCNAME) cannot be specified here as it's used to store the temp Kerberos
          ticket used by WinRM.
        type: list
        elements: str
        default: []
        ini:
        - section: winrm
          key: kinit_env_vars
        vars:
          - name: ansible_winrm_kinit_env_vars
        version_added: '2.12'
      kerberos_mode:
        description:
            - kerberos usage mode.
            - The managed option means Ansible will obtain kerberos ticket.
            - While the manual one means a ticket must already have been obtained by the user.
        choices: [managed, manual]
        vars:
          - name: ansible_winrm_kinit_mode
        type: str
      connection_timeout:
        description:
            - Despite its name, sets both the 'operation' and 'read' timeout settings for the WinRM
              connection.
            - The operation timeout belongs to the WS-Man layer and runs on the winRM-service on the
              managed windows host.
            - The read timeout belongs to the underlying python Request call (http-layer) and runs
              on the ansible controller.
            - The operation timeout sets the WS-Man 'Operation timeout' that runs on the managed
              windows host. The operation timeout specifies how long a command will run on the
              winRM-service before it sends the message 'WinRMOperationTimeoutError' back to the
              client. The client (silently) ignores this message and starts a new instance of the
              operation timeout, waiting for the command to finish (long running commands).
            - The read timeout sets the client HTTP-request timeout and specifies how long the
              client (ansible controller) will wait for data from the server to come back over
              the HTTP-connection (timeout for waiting for in-between messages from the server).
              When this timer expires, an exception will be thrown and the ansible connection
              will be terminated with the error message 'Read timed out'
            - To avoid the above exception to be thrown, the read timeout will be set to 10
              seconds higher than the WS-Man operation timeout, thus make the connection more
              robust on networks with long latency and/or many hops between server and client
              network wise.
            - Setting the difference between the operation and the read timeout to 10 seconds
              aligns it to the defaults used in the winrm-module and the PSRP-module which also
              uses 10 seconds (30 seconds for read timeout and 20 seconds for operation timeout)
            - Corresponds to the C(operation_timeout_sec) and
              C(read_timeout_sec) args in pywinrm so avoid setting these vars
              with this one.
            - The default value is whatever is set in the installed version of
              pywinrm.
        vars:
          - name: ansible_winrm_connection_timeout
        type: int
"""



import base64

import logging

import os

import re

import traceback

import json

import tempfile

import shlex

import subprocess

import time

import typing as t

import xml.etree.ElementTree as ET



from inspect import getfullargspec

from urllib.parse import urlunsplit



HAVE_KERBEROS = False

try:

    import kerberos                                 

    HAVE_KERBEROS = True

except ImportError:

    pass



from ansible import constants as C

from ansible.errors import AnsibleError, AnsibleConnectionFailure

from ansible.errors import AnsibleFileNotFound

from ansible.executor.powershell.module_manifest import _bootstrap_powershell_script

from ansible.module_utils.json_utils import _filter_non_json_lines

from ansible.module_utils.parsing.convert_bool import boolean

from ansible.module_utils.common.text.converters import to_bytes, to_native, to_text

from ansible.plugins.connection import ConnectionBase

from ansible.plugins.shell.powershell import _parse_clixml

from ansible.plugins.shell.powershell import ShellBase as PowerShellBase

from ansible.utils.hashing import secure_hash

from ansible.utils.display import Display





try:

    import winrm

    from winrm.exceptions import WinRMError, WinRMOperationTimeoutError, WinRMTransportError

    from winrm.protocol import Protocol

    import requests.exceptions

    HAS_WINRM = True

    WINRM_IMPORT_ERR = None

except ImportError as e:

    HAS_WINRM = False

    WINRM_IMPORT_ERR = e



try:

    from winrm.exceptions import WSManFaultError

except ImportError:

                                                                          

                                                                 

    class WSManFaultError(Exception):                          

        pass



try:

    import xmltodict

    HAS_XMLTODICT = True

    XMLTODICT_IMPORT_ERR = None

except ImportError as e:

    HAS_XMLTODICT = False

    XMLTODICT_IMPORT_ERR = e



                                                                     

try:

    import ipaddress

    HAS_IPADDRESS = True

except ImportError:

    HAS_IPADDRESS = False



display = Display()





class Connection(ConnectionBase):

    



    transport = 'winrm'

    module_implementation_preferences = ('.ps1', '.exe', '')

    allow_executable = False

    has_pipelining = True

    allow_extras = True



    def __init__(self, *args: t.Any, **kwargs: t.Any) -> None:



        self.always_pipeline_modules = True

        self.has_native_async = True



        self.protocol: winrm.Protocol | None = None

        self.shell_id: str | None = None

        self.delegate = None

        self._shell: PowerShellBase

        self._shell_type = 'powershell'



        super(Connection, self).__init__(*args, **kwargs)



        if not C.DEFAULT_DEBUG:

            logging.getLogger('requests_credssp').setLevel(logging.INFO)

            logging.getLogger('requests_kerberos').setLevel(logging.INFO)

            logging.getLogger('urllib3').setLevel(logging.INFO)



    def _build_winrm_kwargs(self) -> None:

                                                                           

                                                                         

                                                                             

                                       

        self._winrm_host = self.get_option('remote_addr')

        self._winrm_user = self.get_option('remote_user')

        self._winrm_pass = self.get_option('remote_password')



        self._winrm_port = self.get_option('port')



        self._winrm_scheme = self.get_option('scheme')

                                                                              

                                 

        if self._winrm_scheme is None:

            self._winrm_scheme = 'http' if self._winrm_port == 5985 else 'https'



        self._winrm_path = self.get_option('path')

        self._kinit_cmd = self.get_option('kerberos_command')

        self._winrm_transport = self.get_option('transport')

        self._winrm_connection_timeout = self.get_option('connection_timeout')



        if hasattr(winrm, 'FEATURE_SUPPORTED_AUTHTYPES'):

            self._winrm_supported_authtypes = set(winrm.FEATURE_SUPPORTED_AUTHTYPES)

        else:

                                                                                  

            self._winrm_supported_authtypes = set(['plaintext', 'ssl', 'kerberos'])



                                       

        if self._winrm_transport is None or self._winrm_transport[0] is None:

                                                                                                                           

            transport_selector = ['ssl'] if self._winrm_scheme == 'https' else ['plaintext']



            if HAVE_KERBEROS and ((self._winrm_user and '@' in self._winrm_user)):

                self._winrm_transport = ['kerberos'] + transport_selector

            else:

                self._winrm_transport = transport_selector



        unsupported_transports = set(self._winrm_transport).difference(self._winrm_supported_authtypes)



        if unsupported_transports:

            raise AnsibleError('The installed version of WinRM does not support transport(s) %s' %

                               to_native(list(unsupported_transports), nonstring='simplerepr'))



                                                                                                          

        kinit_mode = self.get_option('kerberos_mode')

        if kinit_mode is None:

                                                         

            self._kerb_managed = "kerberos" in self._winrm_transport and (self._winrm_pass is not None and self._winrm_pass != "")

        elif kinit_mode == "managed":

            self._kerb_managed = True

        elif kinit_mode == "manual":

            self._kerb_managed = False



                                                

        internal_kwarg_mask = {'self', 'endpoint', 'transport', 'username', 'password', 'scheme', 'path', 'kinit_mode', 'kinit_cmd'}



        self._winrm_kwargs = dict(username=self._winrm_user, password=self._winrm_pass)

        argspec = getfullargspec(Protocol.__init__)

        supported_winrm_args = set(argspec.args)

        supported_winrm_args.update(internal_kwarg_mask)

        passed_winrm_args = {v.replace('ansible_winrm_', '') for v in self.get_option('_extras')}

        unsupported_args = passed_winrm_args.difference(supported_winrm_args)



                                                                         

        for arg in unsupported_args:

            display.warning("ansible_winrm_{0} unsupported by pywinrm (is an up-to-date version of pywinrm installed?)".format(arg))



                                                                                     

        for arg in passed_winrm_args.difference(internal_kwarg_mask).intersection(supported_winrm_args):

            self._winrm_kwargs[arg] = self.get_option('_extras')['ansible_winrm_%s' % arg]



                                                                                                                        

                                        

    def _kerb_auth(self, principal: str, password: str) -> None:

        if password is None:

            password = ""

        b_password = to_bytes(password, encoding='utf-8', errors='surrogate_or_strict')



        self._kerb_ccache = tempfile.NamedTemporaryFile()

        display.vvvvv("creating Kerberos CC at %s" % self._kerb_ccache.name)

        krb5ccname = "FILE:%s" % self._kerb_ccache.name

        os.environ["KRB5CCNAME"] = krb5ccname

        krb5env = dict(PATH=os.environ["PATH"], KRB5CCNAME=krb5ccname)



                                                                  

        kinit_env_vars = self.get_option('kinit_env_vars')

        for var in kinit_env_vars:

            if var not in krb5env and var in os.environ:

                krb5env[var] = os.environ[var]



                                                                                                                    

                                                                                       

        kinit_cmdline = [self._kinit_cmd]

        kinit_args = self.get_option('kinit_args')

        if kinit_args:

            kinit_args = [to_text(a) for a in shlex.split(kinit_args) if a.strip()]

            kinit_cmdline.extend(kinit_args)



        elif boolean(self.get_option('_extras').get('ansible_winrm_kerberos_delegation', False)):

            kinit_cmdline.append('-f')



        kinit_cmdline.append(principal)



        display.vvvv(f"calling kinit for principal {principal}")



                                                                           

                                                                           

                                                               

        try:

            p = subprocess.Popen(

                kinit_cmdline,

                start_new_session=True,

                stdin=subprocess.PIPE,

                stdout=subprocess.PIPE,

                stderr=subprocess.PIPE,

                env=krb5env,

            )



        except OSError as err:

            err_msg = "Kerberos auth failure when calling kinit cmd "
                      "'%s': %s" % (self._kinit_cmd, to_native(err))

            raise AnsibleConnectionFailure(err_msg)



        stdout, stderr = p.communicate(b_password + b'\n')

        rc = p.returncode



        if rc != 0:

                                                                         

                           

            exp_msg = to_native(stderr.strip())

            exp_msg = exp_msg.replace(to_native(password), "<redacted>")



            err_msg = f"Kerberos auth failure for principal {principal}: {exp_msg}"

            raise AnsibleConnectionFailure(err_msg)



        display.vvvvv("kinit succeeded for principal %s" % principal)



    def _winrm_connect(self) -> winrm.Protocol:

        

        display.vvv("ESTABLISH WINRM CONNECTION FOR USER: %s on PORT %s TO %s" %

                    (self._winrm_user, self._winrm_port, self._winrm_host), host=self._winrm_host)



        winrm_host = self._winrm_host

        if HAS_IPADDRESS:

            display.debug("checking if winrm_host %s is an IPv6 address" % winrm_host)

            try:

                ipaddress.IPv6Address(winrm_host)

            except ipaddress.AddressValueError:

                pass

            else:

                winrm_host = "[%s]" % winrm_host



        netloc = '%s:%d' % (winrm_host, self._winrm_port)

        endpoint = urlunsplit((self._winrm_scheme, netloc, self._winrm_path, '', ''))

        errors = []

        for transport in self._winrm_transport:

            if transport == 'kerberos':

                if not HAVE_KERBEROS:

                    errors.append('kerberos: the python kerberos library is not installed')

                    continue

                if self._kerb_managed:

                    self._kerb_auth(self._winrm_user, self._winrm_pass)

            display.vvvvv('WINRM CONNECT: transport=%s endpoint=%s' % (transport, endpoint), host=self._winrm_host)

            try:

                winrm_kwargs = self._winrm_kwargs.copy()

                if self._winrm_connection_timeout:

                    winrm_kwargs['operation_timeout_sec'] = self._winrm_connection_timeout

                    winrm_kwargs['read_timeout_sec'] = self._winrm_connection_timeout + 10

                protocol = Protocol(endpoint, transport=transport, **winrm_kwargs)



                                                                                         

                if not self.shell_id:

                    self.shell_id = protocol.open_shell(codepage=65001)         

                    display.vvvvv('WINRM OPEN SHELL: %s' % self.shell_id, host=self._winrm_host)



                return protocol

            except Exception as e:

                err_msg = to_text(e).strip()

                if re.search(to_text(r'Operation\s+?timed\s+?out'), err_msg, re.I):

                    raise AnsibleError('the connection attempt timed out')

                m = re.search(to_text(r'Code\s+?(\d{3})'), err_msg)

                if m:

                    code = int(m.groups()[0])

                    if code == 401:

                        err_msg = 'the specified credentials were rejected by the server'

                    elif code == 411:

                        return protocol

                errors.append(u'%s: %s' % (transport, err_msg))

                display.vvvvv(u'WINRM CONNECTION ERROR: %s\n%s' % (err_msg, to_text(traceback.format_exc())), host=self._winrm_host)

        if errors:

            raise AnsibleConnectionFailure(', '.join(map(to_native, errors)))

        else:

            raise AnsibleError('No transport found for WinRM connection')



    def _winrm_write_stdin(self, command_id: str, stdin_iterator: t.Iterable[tuple[bytes, bool]]) -> None:

        for (data, is_last) in stdin_iterator:

            for attempt in range(1, 4):

                try:

                    self._winrm_send_input(self.protocol, self.shell_id, command_id, data, eof=is_last)



                except WinRMOperationTimeoutError:

                                                                         

                                                                               

                                                                           

                                                                             

                                                                              

                                              

                    display.warning(

                        "WSMan OperationTimeout during send input, attempting to continue. "

                        "If this continues to occur, try increasing the connection_timeout "

                        "value for this host."

                    )

                    if not is_last:

                        time.sleep(5)



                except WinRMError as e:

                                                                            

                                                                            

                                                                               

                                      

                                                                              

                                                                       

                    if attempt == 3 or "'wsmanfault_code': '170'" not in str(e):

                        raise



                    display.warning(f"WSMan send failed on attempt {attempt} as the command is busy, trying to send data again")

                    time.sleep(5)

                    continue



                break



    def _winrm_send_input(self, protocol: winrm.Protocol, shell_id: str, command_id: str, stdin: bytes, eof: bool = False) -> None:

        rq = {'env:Envelope': protocol._get_soap_header(

            resource_uri='http://schemas.microsoft.com/wbem/wsman/1/windows/shell/cmd',

            action='http://schemas.microsoft.com/wbem/wsman/1/windows/shell/Send',

            shell_id=shell_id)}

        stream = rq['env:Envelope'].setdefault('env:Body', {}).setdefault('rsp:Send', {})
            .setdefault('rsp:Stream', {})

        stream['@Name'] = 'stdin'

        stream['@CommandId'] = command_id

        stream['#text'] = base64.b64encode(to_bytes(stdin))

        if eof:

            stream['@End'] = 'true'

        protocol.send_message(xmltodict.unparse(rq))



    def _winrm_get_raw_command_output(

        self,

        protocol: winrm.Protocol,

        shell_id: str,

        command_id: str,

    ) -> tuple[bytes, bytes, int, bool]:

        rq = {'env:Envelope': protocol._get_soap_header(

            resource_uri='http://schemas.microsoft.com/wbem/wsman/1/windows/shell/cmd',

            action='http://schemas.microsoft.com/wbem/wsman/1/windows/shell/Receive',

            shell_id=shell_id)}



        stream = rq['env:Envelope'].setdefault('env:Body', {}).setdefault('rsp:Receive', {})
            .setdefault('rsp:DesiredStream', {})

        stream['@CommandId'] = command_id

        stream['#text'] = 'stdout stderr'



        res = protocol.send_message(xmltodict.unparse(rq))

        root = ET.fromstring(res)

        stream_nodes = [

            node for node in root.findall('.//*')

            if node.tag.endswith('Stream')]

        stdout = []

        stderr = []

        return_code = -1

        for stream_node in stream_nodes:

            if not stream_node.text:

                continue

            if stream_node.attrib['Name'] == 'stdout':

                stdout.append(base64.b64decode(stream_node.text.encode('ascii')))

            elif stream_node.attrib['Name'] == 'stderr':

                stderr.append(base64.b64decode(stream_node.text.encode('ascii')))



        command_done = len([

            node for node in root.findall('.//*')

            if node.get('State', '').endswith('CommandState/Done')]) == 1

        if command_done:

            return_code = int(

                next(node for node in root.findall('.//*')

                     if node.tag.endswith('ExitCode')).text)



        return b"".join(stdout), b"".join(stderr), return_code, command_done



    def _winrm_get_command_output(

        self,

        protocol: winrm.Protocol,

        shell_id: str,

        command_id: str,

        try_once: bool = False,

    ) -> tuple[bytes, bytes, int]:

        stdout_buffer, stderr_buffer = [], []

        command_done = False

        return_code = -1



        while not command_done:

            try:

                stdout, stderr, return_code, command_done =
                    self._winrm_get_raw_command_output(protocol, shell_id, command_id)

                stdout_buffer.append(stdout)

                stderr_buffer.append(stderr)



                                                                               

                                       

                try_once = False

            except WinRMOperationTimeoutError:

                                                                                    

                                                                               

                if try_once:

                    break

                continue

        return b''.join(stdout_buffer), b''.join(stderr_buffer), return_code



    def _winrm_exec(

        self,

        command: str,

        args: t.Iterable[bytes | str] = (),

        from_exec: bool = False,

        stdin_iterator: t.Iterable[tuple[bytes, bool]] = None,

    ) -> tuple[int, bytes, bytes]:

        if not self.protocol:

            self.protocol = self._winrm_connect()

            self._connected = True

        if from_exec:

            display.vvvvv("WINRM EXEC %r %r" % (command, args), host=self._winrm_host)

        else:

            display.vvvvvv("WINRM EXEC %r %r" % (command, args), host=self._winrm_host)

        command_id = None

        try:

            stdin_push_failed = False

            command_id = self._winrm_run_command(

                to_bytes(command),

                tuple(map(to_bytes, args)),

                console_mode_stdin=(stdin_iterator is None),

            )



            try:

                if stdin_iterator:

                    self._winrm_write_stdin(command_id, stdin_iterator)



            except Exception as ex:

                display.error_as_warning("ERROR DURING WINRM SEND INPUT. Attempting to recover.", ex)

                stdin_push_failed = True



                                                                            

                                                                        

            b_stdout, b_stderr, rc = self._winrm_get_command_output(

                self.protocol,

                self.shell_id,

                command_id,

                try_once=stdin_push_failed,

            )

            stdout = to_text(b_stdout)

            stderr = to_text(b_stderr)



            if from_exec:

                display.vvvvv('WINRM RESULT <Response code %d, out %r, err %r>' % (rc, stdout, stderr), host=self._winrm_host)

            display.vvvvvv('WINRM RC %d' % rc, host=self._winrm_host)

            display.vvvvvv('WINRM STDOUT %s' % stdout, host=self._winrm_host)

            display.vvvvvv('WINRM STDERR %s' % stderr, host=self._winrm_host)



                                                                               

                                 

            if b_stderr.startswith(b"#< CLIXML"):

                b_stderr = _parse_clixml(b_stderr)

                stderr = to_text(stderr)



            if stdin_push_failed:

                                                                                                                      

                                                                                              

                try:

                    filtered_output, dummy = _filter_non_json_lines(stdout)

                    json.loads(filtered_output)

                except ValueError:

                                                                                              

                    raise AnsibleError(f'winrm send_input failed; \nstdout: {stdout}\nstderr {stderr}')



            return rc, b_stdout, b_stderr

        except requests.exceptions.Timeout as exc:

            raise AnsibleConnectionFailure('winrm connection error: %s' % to_native(exc))

        finally:

            if command_id:

                                                                              

                                                                           

                                                                              

                                                                             

                                                                         

                                                                   

                try:

                    self.protocol.cleanup_command(self.shell_id, command_id)

                except WinRMTransportError as e:

                    if e.code != 400:

                        raise



                    display.warning("Failed to cleanup running WinRM command, resources might still be in use on the target server")



    def _winrm_run_command(

        self,

        command: bytes,

        args: tuple[bytes, ...],

        console_mode_stdin: bool = False,

    ) -> str:

        

        try:

            return self.protocol.run_command(

                self.shell_id,

                command,

                args,

                console_mode_stdin=console_mode_stdin,

            )

        except WSManFaultError as fault_error:

            if fault_error.wmierror_code != 0x803381A6:

                raise



                                                            

                                                                        

                                                                       

                                                                         

                                               

            display.vvvvv("Shell operation quota exceeded, re-creating shell", host=self._winrm_host)

            self.close()

            self._connect()

            return self.protocol.run_command(

                self.shell_id,

                command,

                args,

                console_mode_stdin=console_mode_stdin,

            )



    def _connect(self) -> Connection:



        if not HAS_WINRM:

            raise AnsibleError("winrm or requests is not installed: %s" % to_native(WINRM_IMPORT_ERR))

        elif not HAS_XMLTODICT:

            raise AnsibleError("xmltodict is not installed: %s" % to_native(XMLTODICT_IMPORT_ERR))



        super(Connection, self)._connect()

        if not self.protocol:

            self._build_winrm_kwargs()                                         

            self.protocol = self._winrm_connect()

            self._connected = True

        return self



    def reset(self) -> None:

        if not self._connected:

            return

        self.protocol = None

        self.shell_id = None

        self._connect()



    def _wrapper_payload_stream(self, payload: bytes, buffer_size: int = 200000) -> t.Iterable[tuple[bytes, bool]]:

        payload_bytes = to_bytes(payload)

        byte_count = len(payload_bytes)

        for i in range(0, byte_count, buffer_size):

            yield payload_bytes[i:i + buffer_size], i + buffer_size >= byte_count



    def exec_command(self, cmd: str, in_data: bytes | None = None, sudoable: bool = True) -> tuple[int, bytes, bytes]:

        super(Connection, self).exec_command(cmd, in_data=in_data, sudoable=sudoable)



        encoded_prefix = self._shell._encode_script('', as_list=False, strict_mode=False, preserve_rc=False)

        if cmd.startswith(encoded_prefix) or cmd.startswith("type "):

                                                                              

                                                                             

                                                                             

                                                                            

            cmd_parts = cmd.split(" ")

        else:

            cmd_parts = self._shell._encode_script(cmd, as_list=True, strict_mode=False, preserve_rc=False)



                                                 

        display.vvv("EXEC (via pipeline wrapper)")



        stdin_iterator = None



        if in_data:

            stdin_iterator = self._wrapper_payload_stream(in_data)



        return self._winrm_exec(cmd_parts[0], cmd_parts[1:], from_exec=True, stdin_iterator=stdin_iterator)



                                                                       

    def _put_file_stdin_iterator(

        self,

        initial_stdin: bytes,

        in_path: str,

        out_path: str,

        buffer_size: int = 250000,

    ) -> t.Iterable[tuple[bytes, bool]]:

        yield initial_stdin, False



        in_size = os.path.getsize(to_bytes(in_path, errors='surrogate_or_strict'))

        offset = 0

        with open(to_bytes(in_path, errors='surrogate_or_strict'), 'rb') as in_file:

            for out_data in iter((lambda: in_file.read(buffer_size)), b''):

                offset += len(out_data)

                self._display.vvvvv('WINRM PUT "%s" to "%s" (offset=%d size=%d)' % (in_path, out_path, offset, len(out_data)), host=self._winrm_host)

                                                                                                                                                            

                b64_data = base64.b64encode(out_data) + b'\r\n'

                                                                                                                                

                yield b64_data, (in_file.tell() == in_size)



            if offset == 0:                                                        

                yield b"", True



    def put_file(self, in_path: str, out_path: str) -> None:

        super(Connection, self).put_file(in_path, out_path)

        out_path = self._shell._unquote(out_path)

        display.vvv('PUT "%s" TO "%s"' % (in_path, out_path), host=self._winrm_host)

        if not os.path.exists(to_bytes(in_path, errors='surrogate_or_strict')):

            raise AnsibleFileNotFound('file or module does not exist: "%s"' % to_native(in_path))



        copy_script, copy_script_stdin = _bootstrap_powershell_script('winrm_put_file.ps1', {

            'Path': out_path,

        }, has_input=True)

        cmd_parts = self._shell._encode_script(copy_script, as_list=True, strict_mode=False, preserve_rc=False)



        status_code, b_stdout, b_stderr = self._winrm_exec(

            cmd_parts[0],

            cmd_parts[1:],

            stdin_iterator=self._put_file_stdin_iterator(copy_script_stdin, in_path, out_path),

        )

        stdout = to_text(b_stdout)

        stderr = to_text(b_stderr)



        if status_code != 0:

            raise AnsibleError(stderr)



        try:

            put_output = json.loads(stdout)

        except ValueError:

                                                      

            raise AnsibleError('winrm put_file failed; \nstdout: %s\nstderr %s' % (stdout, stderr))



        remote_sha1 = put_output.get("sha1")

        if not remote_sha1:

            raise AnsibleError("Remote sha1 was not returned")



        local_sha1 = secure_hash(in_path)



        if not remote_sha1 == local_sha1:

            raise AnsibleError("Remote sha1 hash {0} does not match local hash {1}".format(to_native(remote_sha1), to_native(local_sha1)))



    def fetch_file(self, in_path: str, out_path: str) -> None:

        super(Connection, self).fetch_file(in_path, out_path)

        in_path = self._shell._unquote(in_path)

        out_path = out_path.replace('\\', '/')

                                                                                                   

        display.vvv('FETCH "%s" TO "%s"' % (in_path, out_path), host=self._winrm_host)

        buffer_size = 2**19                

        out_file = None

        try:

            offset = 0

            while True:

                try:

                    script, in_data = _bootstrap_powershell_script('winrm_fetch_file.ps1', {

                        'Path': in_path,

                        'BufferSize': buffer_size,

                        'Offset': offset,

                    })

                    display.vvvvv('WINRM FETCH "%s" to "%s" (offset=%d)' % (in_path, out_path, offset), host=self._winrm_host)

                    cmd_parts = self._shell._encode_script(script, as_list=True, preserve_rc=False)

                    status_code, b_stdout, b_stderr = self._winrm_exec(cmd_parts[0], cmd_parts[1:], stdin_iterator=self._wrapper_payload_stream(in_data))

                    stdout = to_text(b_stdout)

                    stderr = to_text(b_stderr)



                    if status_code != 0:

                        raise OSError(stderr)

                    if stdout.strip() == '[DIR]':

                        data = None

                    else:

                        data = base64.b64decode(stdout.strip())

                    if data is None:

                        break

                    else:

                        if not out_file:

                                                                                                  

                            if os.path.isdir(to_bytes(out_path, errors='surrogate_or_strict')):

                                break

                            out_file = open(to_bytes(out_path, errors='surrogate_or_strict'), 'wb')

                        out_file.write(data)

                        if len(data) < buffer_size:

                            break

                        offset += len(data)

                except Exception:

                    traceback.print_exc()

                    raise AnsibleError('failed to transfer file to "%s"' % to_native(out_path))

        finally:

            if out_file:

                out_file.close()



    def close(self) -> None:

        if self.protocol and self.shell_id:

            display.vvvvv('WINRM CLOSE SHELL: %s' % self.shell_id, host=self._winrm_host)

            self.protocol.close_shell(self.shell_id)

        self.shell_id = None

        self.protocol = None

        self._connected = False

