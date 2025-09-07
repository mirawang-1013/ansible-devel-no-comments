                                                              

                                    

                                                                                            

from __future__ import annotations



DOCUMENTATION = """
name: powershell
version_added: historical
short_description: Windows PowerShell
description:
- The only option when using 'winrm' or 'psrp' as a connection plugin.
- Can also be used when using 'ssh' as a connection plugin and the C(DefaultShell) has been configured to PowerShell.
extends_documentation_fragment:
- shell_windows
"""



import base64

import os

import re

import shlex

import xml.etree.ElementTree as ET

import ntpath



from ansible.executor.powershell.module_manifest import _bootstrap_powershell_script, _get_powershell_script

from ansible.module_utils.common.text.converters import to_bytes, to_text

from ansible.plugins.shell import ShellBase, _ShellCommand

from ansible.utils.display import Display





display = Display()



                                                                           

                                                                               

                                                

_STRING_DESERIAL_FIND = re.compile(rb"\x00_\x00x((?:\x00[a-fA-F0-9]){4})\x00_")



_common_args = ['PowerShell', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Unrestricted']





def _replace_stderr_clixml(stderr: bytes) -> bytes:

    

    clixml_header = b"#< CLIXML\r\n"



    if stderr.find(clixml_header) == -1:

        return stderr



    lines: list[bytes] = []

    is_clixml = False

    for line in stderr.splitlines(True):

        if is_clixml:

            is_clixml = False



                                                                          

                                                                              

            end_idx = line.find(b"</Objs>")

            if end_idx == -1:

                lines.append(clixml_header)

                lines.append(line)

                continue



            clixml = line[: end_idx + 7]

            remaining = line[end_idx + 7 :]



                                                                            

                                                                            

                              

            try:

                clixml.decode("utf-8")

            except UnicodeDecodeError:

                                                                               

                                                      

                clixml_text = clixml.decode("cp437")

                clixml = clixml_text.encode("utf-8")



            try:

                decoded_clixml = _parse_clixml(clixml)

                lines.append(decoded_clixml)

                if remaining:

                    lines.append(remaining)



            except Exception:

                                                                           

                               

                lines.append(clixml_header)

                lines.append(line)



        elif line == clixml_header:

                                                                

            is_clixml = True



        else:

            lines.append(line)



                                                                                 

                                           

    if is_clixml:

        lines.append(clixml_header)



    return b"".join(lines)





def _parse_clixml(data: bytes, stream: str = "Error") -> bytes:

    

    lines: list[str] = []



                                                                             

                                                                         

                                                                             

                                                                               

                                                                             

                                                                            

    def rplcr(matchobj: re.Match) -> bytes:

        match_hex = matchobj.group(1)

        hex_string = match_hex.decode("utf-16-be")

        return base64.b16decode(hex_string.upper())



                                                                                     

                                                                   

                                                                                        

                                                     

    while data:

        start_idx = data.find(b"<Objs ")

        end_idx = data.find(b"</Objs>")

        if start_idx == -1 or end_idx == -1:

            break



        end_idx += 7

        current_element = data[start_idx:end_idx]

        data = data[end_idx:]



        clixml = ET.fromstring(current_element)

        namespace_match = re.match(r'{(.*)}', clixml.tag)

        namespace = f"{ {namespace_match.group(1)}} " if namespace_match else ""



        entries = clixml.findall("./%sS" % namespace)

        if not entries:

            continue



                                                                                  

        if lines:

            lines.append("\r\n")



        for string_entry in entries:

            actual_stream = string_entry.attrib.get('S', None)

            if actual_stream != stream:

                continue



            b_line = (string_entry.text or "").encode("utf-16-be")

            b_escaped = re.sub(_STRING_DESERIAL_FIND, rplcr, b_line)



            lines.append(b_escaped.decode("utf-16-be", errors="surrogatepass"))



    return to_bytes(''.join(lines), errors="surrogatepass")





class ShellModule(ShellBase):



                                                     

                                                                         

                

    COMPATIBLE_SHELLS = frozenset()                        

                                                                           

    SHELL_FAMILY = 'powershell'



                                                                          

    _CONSOLE_ENCODING = "try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding } catch {}"

    _SHELL_REDIRECT_ALLNULL = '> $null'

    _SHELL_AND = ';'



                                                                     

    _IS_WINDOWS = True



                                     



    def env_prefix(self, **kwargs):

                                                                      

        return ""



    def join_path(self, *args):

                                                                                     

        parts = [ntpath.normpath(self._unquote(arg)) for arg in args]



                                                                                                    

                                                                                                       

                                               

        return ntpath.join(parts[0], *[part.strip('\\') for part in parts[1:]])



    def get_remote_filename(self, pathname):

                                                             

        base_name = os.path.basename(pathname.strip())

        name, ext = os.path.splitext(base_name.strip())

        if ext.lower() not in ['.ps1', '.exe']:

            return name + '.ps1'



        return base_name.strip()



    def path_has_trailing_slash(self, path):

                                                                 

        path = self._unquote(path)

        return path.endswith('/') or path.endswith('\\')



    def chmod(self, paths, mode):

        raise NotImplementedError('chmod is not implemented for Powershell')



    def chown(self, paths, user):

        raise NotImplementedError('chown is not implemented for Powershell')



    def set_user_facl(self, paths, user, mode):

        raise NotImplementedError('set_user_facl is not implemented for Powershell')



    def remove(self, path, recurse=False):

        path = self._escape(self._unquote(path))

        if recurse:

            return self._encode_script("""Remove-Item '%s' -Force -Recurse;""" % path)

        else:

            return self._encode_script("""Remove-Item '%s' -Force;""" % path)



    def mkdtemp(

        self,

        basefile: str | None = None,

        system: bool = False,

        mode: int = 0o700,

        tmpdir: str | None = None,

    ) -> str:

                                                                            

                                                                                

        if not basefile:

            basefile = self.__class__._generate_temp_dir_name()

        basefile = self._escape(self._unquote(basefile))

        basetmpdir = self._escape(tmpdir if tmpdir else self.get_option('remote_tmp'))



        script = f"""
        {self._CONSOLE_ENCODING}
        $tmp_path = [System.Environment]::ExpandEnvironmentVariables('{basetmpdir}')
        $tmp = New-Item -Type Directory -Path $tmp_path -Name '{basefile}'
        Write-Output -InputObject $tmp.FullName
        """

        return self._encode_script(script.strip())



    def _mkdtemp2(

        self,

        basefile: str | None = None,

        system: bool = False,

        mode: int = 0o700,

        tmpdir: str | None = None,

    ) -> _ShellCommand:

                                                                           

                              

        if not basefile:

            basefile = self.__class__._generate_temp_dir_name()



        basefile = self._unquote(basefile)

        basetmpdir = tmpdir if tmpdir else self.get_option('remote_tmp')



        script, stdin = _bootstrap_powershell_script("powershell_mkdtemp.ps1", {

            'Directory': basetmpdir,

            'Name': basefile,

        })



        return _ShellCommand(

            command=self._encode_script(script),

            input_data=stdin,

        )



    def expand_user(

        self,

        user_home_path: str,

        username: str = '',

    ) -> str:

                                                                            

                                                                                  

        user_home_path = self._unquote(user_home_path)

        if user_home_path == '~':

            script = 'Write-Output (Get-Location).Path'

        elif user_home_path.startswith('~\\'):

            script = "Write-Output ((Get-Location).Path + '%s')" % self._escape(user_home_path[1:])

        else:

            script = "Write-Output '%s'" % self._escape(user_home_path)

        return self._encode_script(f"{self._CONSOLE_ENCODING}; {script}")



    def _expand_user2(

        self,

        user_home_path: str,

        username: str = '',

    ) -> _ShellCommand:

        user_home_path = self._unquote(user_home_path)

        script, stdin = _bootstrap_powershell_script("powershell_expand_user.ps1", {

            'Path': user_home_path,

        })



        return _ShellCommand(

            command=self._encode_script(script),

            input_data=stdin,

        )



    def exists(self, path):

        path = self._escape(self._unquote(path))

        script = """
            If (Test-Path '%s')
            {
                $res = 0;
            }
            Else
            {
                $res = 1;
            }
            Write-Output '$res';
            Exit $res;
         """ % path

        return self._encode_script(script)



    def checksum(self, path, *args, **kwargs):

        display.deprecated(

            msg="The `ShellModule.checksum` method is deprecated.",

            version="2.23",

            help_text="Use `ActionBase._execute_remote_stat()` instead.",

        )

        path = self._escape(self._unquote(path))

        script = """
            If (Test-Path -PathType Leaf '%(path)s')
            {
                $sp = new-object -TypeName System.Security.Cryptography.SHA1CryptoServiceProvider;
                $fp = [System.IO.File]::Open('%(path)s', [System.IO.Filemode]::Open, [System.IO.FileAccess]::Read);
                [System.BitConverter]::ToString($sp.ComputeHash($fp)).Replace("-", "").ToLower();
                $fp.Dispose();
            }
            ElseIf (Test-Path -PathType Container '%(path)s')
            {
                Write-Output "3";
            }
            Else
            {
                Write-Output "1";
            }
        """ % dict(path=path)

        return self._encode_script(script)



    def build_module_command(self, env_string, shebang, cmd, arg_path=None):

        bootstrap_wrapper = _get_powershell_script("bootstrap_wrapper.ps1")



                           

        if cmd == '':

            return self._encode_script(script=bootstrap_wrapper, strict_mode=False, preserve_rc=False)



                        



        cmd_parts = shlex.split(cmd, posix=False)

        cmd_parts = list(map(to_text, cmd_parts))

        if shebang and shebang.lower() == '#!powershell':

            if arg_path:

                                                                                

                       

                script_path = self._unquote(cmd_parts[0])

                if not script_path.lower().endswith('.ps1'):

                    script_path += '.ps1'



                cmd_parts.insert(0, '-File')

                cmd_parts[1] = f'"{script_path}"'

                if arg_path:

                    cmd_parts.append(f'"{arg_path}"')



                wrapper_cmd = " ".join(_common_args + cmd_parts)

                return wrapper_cmd



            else:

                                                                                  

                                                                                     

                          

                wrapper_cmd = "type " + cmd_parts[0] + " | " + self._encode_script(script=bootstrap_wrapper, strict_mode=False, preserve_rc=False)

                return wrapper_cmd



        elif shebang and shebang.startswith('#!'):

            cmd_parts.insert(0, shebang[2:])

        elif not shebang:

                                                  

            cmd_parts[0] = self._unquote(cmd_parts[0])

            cmd_parts.append(arg_path)

        script = """
            Try
            {
                %s
                %s
            }
            Catch
            {
                $_obj = @{ failed = $true }
                If ($_.Exception.GetType)
                {
                    $_obj.Add('msg', $_.Exception.Message)
                }
                Else
                {
                    $_obj.Add('msg', $_.ToString())
                }
                If ($_.InvocationInfo.PositionMessage)
                {
                    $_obj.Add('exception', $_.InvocationInfo.PositionMessage)
                }
                ElseIf ($_.ScriptStackTrace)
                {
                    $_obj.Add('exception', $_.ScriptStackTrace)
                }
                Try
                {
                    $_obj.Add('error_record', ($_ | ConvertTo-Json | ConvertFrom-Json))
                }
                Catch
                {
                }
                Echo $_obj | ConvertTo-Json -Compress -Depth 99
                Exit 1
            }
        """ % (env_string, ' '.join(cmd_parts))

        return self._encode_script(script, preserve_rc=False)



    def wrap_for_exec(self, cmd):

        return '& %s; exit $LASTEXITCODE' % cmd



    def _unquote(self, value):

        

        value = to_text(value or '')

        m = re.match(r'^\s*?\'(.*?)\'\s*?$', value)

        if m:

            return m.group(1)

        m = re.match(r'^\s*?"(.*?)"\s*?$', value)

        if m:

            return m.group(1)

        return value



    def _escape(self, value):

        

                                                                      

                                                                                                                                                                       

        return re.compile(u"(['\u2018\u2019\u201a\u201b])").sub(u'\\1\\1', value)



    def _encode_script(self, script, as_list=False, strict_mode=True, preserve_rc=True):

        

        script = to_text(script)



        if script == u'-':

            cmd_parts = _common_args + ['-Command', '-']



        else:

            if strict_mode:

                script = u'Set-StrictMode -Version Latest\r\n%s' % script

                                                                                                                   

                                                                                                                            

            if preserve_rc:

                script = u'%s\r\nIf (-not $?) { If (Get-Variable LASTEXITCODE -ErrorAction SilentlyContinue) { exit $LASTEXITCODE } Else { exit 1 } }\r\n'
                    % script

            script = '\n'.join([x.strip() for x in script.splitlines() if x.strip()])

            encoded_script = to_text(base64.b64encode(script.encode('utf-16-le')), 'utf-8')

            cmd_parts = _common_args + ['-EncodedCommand', encoded_script]



        if as_list:

            return cmd_parts

        return ' '.join(cmd_parts)

