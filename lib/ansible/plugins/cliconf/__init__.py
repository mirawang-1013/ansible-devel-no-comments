 

                       

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

 

from __future__ import annotations



from abc import abstractmethod

from functools import wraps



from ansible.plugins import AnsiblePlugin

from ansible.errors import AnsibleError, AnsibleConnectionFailure

from ansible.module_utils.common.text.converters import to_bytes, to_text



try:

    from scp import SCPClient

    HAS_SCP = True

except ImportError:

    HAS_SCP = False





def enable_mode(func):

    @wraps(func)

    def wrapped(self, *args, **kwargs):

        prompt = self._connection.get_prompt()

        if not to_text(prompt, errors='surrogate_or_strict').strip().endswith('#'):

            raise AnsibleError('operation requires privilege escalation')

        return func(self, *args, **kwargs)

    return wrapped





class CliconfBase(AnsiblePlugin):

    



    __rpc__ = ['get_config', 'edit_config', 'get_capabilities', 'get', 'enable_response_logging', 'disable_response_logging']



    def __init__(self, connection):

        super(CliconfBase, self).__init__()

        self._connection = connection

        self.history = list()

        self.response_logging = False



    def _alarm_handler(self, signum, frame):

        

        self._connection.queue_message('log', 'closing shell due to command timeout (%s seconds).' % self._connection._play_context.timeout)

        self.close()



    def send_command(self, command=None, prompt=None, answer=None, sendonly=False, newline=True, prompt_retry_check=False, check_all=False):

        

        kwargs = {

            'command': to_bytes(command),

            'sendonly': sendonly,

            'newline': newline,

            'prompt_retry_check': prompt_retry_check,

            'check_all': check_all

        }



        if prompt is not None:

            if isinstance(prompt, list):

                kwargs['prompt'] = [to_bytes(p) for p in prompt]

            else:

                kwargs['prompt'] = to_bytes(prompt)

        if answer is not None:

            if isinstance(answer, list):

                kwargs['answer'] = [to_bytes(p) for p in answer]

            else:

                kwargs['answer'] = to_bytes(answer)



        resp = self._connection.send(**kwargs)



        if not self.response_logging:

            self.history.append(('*****', '*****'))

        else:

            self.history.append((kwargs['command'], resp))



        return resp



    def get_base_rpc(self):

        

        return self.__rpc__



    def get_history(self):

        

        return self.history



    def reset_history(self):

        

        self.history = list()



    def enable_response_logging(self):

        

        self.response_logging = True



    def disable_response_logging(self):

        

        self.response_logging = False



    @abstractmethod

    def get_config(self, source='running', flags=None, format=None):

        

        pass



    @abstractmethod

    def edit_config(self, candidate=None, commit=True, replace=None, diff=False, comment=None):

        

        pass



    @abstractmethod

    def get(self, command=None, prompt=None, answer=None, sendonly=False, newline=True, output=None, check_all=False):

        

        pass



    @abstractmethod

    def get_capabilities(self):

        

        result = {}

        result['rpc'] = self.get_base_rpc()

        result['device_info'] = self.get_device_info()

        result['network_api'] = 'cliconf'

        return result



    @abstractmethod

    def get_device_info(self):

        

        pass



    def commit(self, comment=None):

        

        return self._connection.method_not_found("commit is not supported by network_os %s" % self._play_context.network_os)



    def discard_changes(self):

        

        return self._connection.method_not_found("discard_changes is not supported by network_os %s" % self._play_context.network_os)



    def rollback(self, rollback_id, commit=True):

        

        pass



    def copy_file(self, source=None, destination=None, proto='scp', timeout=30):

        

        ssh = self._connection.paramiko_conn._connect_uncached()

        if proto == 'scp':

            if not HAS_SCP:

                raise AnsibleError("Required library scp is not installed.  Please install it using `pip install scp`")

            with SCPClient(ssh.get_transport(), socket_timeout=timeout) as scp:

                out = scp.put(source, destination)

        elif proto == 'sftp':

            with ssh.open_sftp() as sftp:

                sftp.put(source, destination)



    def get_file(self, source=None, destination=None, proto='scp', timeout=30):

        

        ssh = self._connection.paramiko_conn._connect_uncached()

        if proto == 'scp':

            if not HAS_SCP:

                raise AnsibleError("Required library scp is not installed.  Please install it using `pip install scp`")

            try:

                with SCPClient(ssh.get_transport(), socket_timeout=timeout) as scp:

                    scp.get(source, destination)

            except EOFError:

                                            

                pass

        elif proto == 'sftp':

            with ssh.open_sftp() as sftp:

                sftp.get(source, destination)



    def get_diff(self, candidate=None, running=None, diff_match=None, diff_ignore_lines=None, path=None, diff_replace=None):

        

        pass



    def run_commands(self, commands=None, check_rc=True):

        

        pass



    def check_edit_config_capability(self, operations, candidate=None, commit=True, replace=None, comment=None):



        if not candidate and not replace:

            raise ValueError("must provide a candidate or replace to load configuration")



        if commit not in (True, False):

            raise ValueError("'commit' must be a bool, got %s" % commit)



        if replace and not operations['supports_replace']:

            raise ValueError("configuration replace is not supported")



        if comment and not operations.get('supports_commit_comment', False):

            raise ValueError("commit comment is not supported")



        if replace and not operations.get('supports_replace', False):

            raise ValueError("configuration replace is not supported")



    def set_cli_prompt_context(self):

        

        pass



    def _update_cli_prompt_context(self, config_context=None, exit_command='exit'):

        

        out = self._connection.get_prompt()

        if out is None:

            raise AnsibleConnectionFailure(message=u'cli prompt is not identified from the last received'

                                                   u' response window: %s' % self._connection._last_recv_window)



        while True:

            out = to_text(out, errors='surrogate_then_replace').strip()

            if config_context and out.endswith(config_context):

                self._connection.queue_message('vvvv', 'wrong context, sending exit to device')

                self.send_command(exit_command)

                out = self._connection.get_prompt()

            else:

                break

