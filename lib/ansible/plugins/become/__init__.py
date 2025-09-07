                       

                                      

                                                                                            

from __future__ import annotations



import re

import shlex



from abc import abstractmethod

from secrets import choice

from string import ascii_lowercase

from gettext import dgettext



from ansible.errors import AnsibleError

from ansible.module_utils.common.text.converters import to_bytes

from ansible.plugins import AnsiblePlugin

from ansible.utils import display as _display





def _gen_id(length=32):

    

    return ''.join(choice(ascii_lowercase) for x in range(length))





class BecomeBase(AnsiblePlugin):



    name = None                    



                                                     

    fail = tuple()                         

    missing = tuple()                         



                                                                            

                                   

    require_tty = False



                                            

    pipelining = True



                     

    prompt = ''



    def __init__(self):

        super(BecomeBase, self).__init__()

        self._id = ''

        self.success = ''



    def get_option(self, option, hostvars=None, playcontext=None):

        

                                                                                                     

        try:

            return super(BecomeBase, self).get_option(option, hostvars=hostvars)

        except KeyError:

            pc_fallback = ['become_user', 'become_pass', 'become_flags', 'become_exe']

            if option not in pc_fallback:

                raise



            return getattr(playcontext, option, None)



    def expect_prompt(self) -> bool:

        

        return bool(self.prompt and self.get_option('become_pass'))



    def _build_success_command(self, cmd, shell, noexe=False):

        if not all((cmd, shell, self.success)):

            return cmd



        try:

            cmd = shlex.quote('%s %s %s %s' % (shell.ECHO, self.success, shell.COMMAND_SEP, cmd))

        except AttributeError as ex:

            raise AnsibleError(f'The {shell._load_name!r} shell plugin does not support become. It is missing the {ex.name!r} attribute.')

        exe = getattr(shell, 'executable', None)

        if exe and not noexe:

            cmd = '%s -c %s' % (exe, cmd)

        return cmd



    @abstractmethod

    def build_become_command(self, cmd, shell):

        self._id = _gen_id()

        self.success = 'BECOME-SUCCESS-%s' % self._id



    def strip_become_prompt(self, data: bytes) -> bytes:

        

        if not self.prompt or not isinstance(self.prompt, (str, bytes)) or not self.expect_prompt():

            return data



        return self._strip_through_prefix(self.prompt, data)



    def strip_become_success(self, data: bytes) -> bytes:

        

        return self._strip_through_prefix(self.success, data)



    @staticmethod

    def _strip_through_prefix(match: str | bytes, data: bytes) -> bytes:

        

        return re.sub(br'^.*?' + re.escape(to_bytes(match)) + br'\s*', b'', data, count=1, flags=re.DOTALL)



    def check_success(self, b_output):

        b_success = to_bytes(self.success)

        return any(b_success in l.rstrip() for l in b_output.splitlines(True))



    def check_password_prompt(self, b_output):

        

        if self.prompt:

            b_prompt = to_bytes(self.prompt).strip()

            return any(l.strip().startswith(b_prompt) for l in b_output.splitlines())

        return False



    def _check_password_error(self, b_out, msg):

        

        b_fail = to_bytes(dgettext(self.name, msg))

        return b_fail and b_fail in b_out



    def check_incorrect_password(self, b_output):

        for errstring in self.fail:

            if self._check_password_error(b_output, errstring):

                return True

        return False



    def check_missing_password(self, b_output):

        for errstring in self.missing:

            if self._check_password_error(b_output, errstring):

                return True

        return False

