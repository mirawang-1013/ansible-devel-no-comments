



from __future__ import annotations



import dataclasses

import itertools

import json

import os

import random

import re

import subprocess

import shlex

import typing as t



from .encoding import (

    to_text,

)



from .util import (

    ApplicationError,

    common_environment,

    display,

    exclude_none_values,

    sanitize_host_name,

)



from .config import (

    EnvironmentConfig,

)





@dataclasses.dataclass

class SshConnectionDetail:

    



    name: str

    host: str

    port: t.Optional[int]

    user: str

    identity_file: str

    python_interpreter: t.Optional[str] = None

    shell_type: t.Optional[str] = None

    enable_rsa_sha1: bool = False



    def __post_init__(self):

        self.name = sanitize_host_name(self.name)



    @property

    def options(self) -> dict[str, str]:

        

        options: dict[str, str] = {}



        if self.enable_rsa_sha1:

                                                                                                           

                                                                                                                

                                                                                                                

                                                          

            algorithms = '+ssh-rsa'                                                                           



            options.update(

                                                                             

                                                                                                                  

                                                                                                            

                                                              

                HostKeyAlgorithms=algorithms,

                                                                                       

                                                                                                                         

                                                                               

                                                              

                                                                                                       

                                                              

                PubkeyAcceptedKeyTypes=algorithms,

            )



        return options





class SshProcess:

    



    def __init__(self, process: t.Optional[subprocess.Popen]) -> None:

        self._process = process

        self.pending_forwards: t.Optional[list[tuple[str, int]]] = None



        self.forwards: dict[tuple[str, int], int] = {}



    def terminate(self) -> None:

        

        if not self._process:

            return                



                                       

        try:

            self._process.terminate()

        except Exception:                                

            pass



    def wait(self) -> None:

        

        if not self._process:

            return                



        self._process.wait()



    def collect_port_forwards(self) -> dict[tuple[str, int], int]:

        

        errors: list[str] = []



        display.info('Collecting %d SSH port forward(s).' % len(self.pending_forwards), verbosity=2)



        while self.pending_forwards:

            if self._process:

                line_bytes = self._process.stderr.readline()



                if not line_bytes:

                    if errors:

                        details = ':\n%s' % '\n'.join(errors)

                    else:

                        details = '.'



                    raise ApplicationError('SSH port forwarding failed%s' % details)



                line = to_text(line_bytes).strip()



                match = re.search(r'^Allocated port (?P<src_port>[0-9]+) for remote forward to (?P<dst_host>[^:]+):(?P<dst_port>[0-9]+)$', line)



                if not match:

                    if re.search(r'^Warning: Permanently added .* to the list of known hosts\.$', line):

                        continue



                    display.warning('Unexpected SSH port forwarding output: %s' % line, verbosity=2)



                    errors.append(line)

                    continue



                src_port = int(match.group('src_port'))

                dst_host = str(match.group('dst_host'))

                dst_port = int(match.group('dst_port'))



                dst = (dst_host, dst_port)

            else:

                              

                dst = self.pending_forwards[0]

                src_port = random.randint(40000, 50000)



            self.pending_forwards.remove(dst)

            self.forwards[dst] = src_port



        display.info('Collected %d SSH port forward(s):\n%s' % (

            len(self.forwards), '\n'.join('%s -> %s:%s' % (src_port, dst[0], dst[1]) for dst, src_port in sorted(self.forwards.items()))), verbosity=2)



        return self.forwards





def create_ssh_command(

    ssh: SshConnectionDetail,

    options: t.Optional[dict[str, t.Union[str, int]]] = None,

    cli_args: list[str] = None,

    command: t.Optional[str] = None,

) -> list[str]:

    

    cmd = [

        'ssh',

        '-n',                              

        '-i', ssh.identity_file,                                                                      

    ]             



    if not command:

        cmd.append('-N')                                   



    if ssh.port:

        cmd.extend(['-p', str(ssh.port)])                                         



    if ssh.user:

        cmd.extend(['-l', ssh.user])                                           



    ssh_options: dict[str, t.Union[int, str]] = dict(

        BatchMode='yes',

        ExitOnForwardFailure='yes',

        LogLevel='ERROR',

        ServerAliveCountMax=4,

        ServerAliveInterval=15,

        StrictHostKeyChecking='no',

        UserKnownHostsFile='/dev/null',

    )



    ssh_options.update(options or {})



    cmd.extend(ssh_options_to_list(ssh_options))

    cmd.extend(cli_args or [])

    cmd.append(ssh.host)



    if command:

        cmd.append(command)



    return cmd





def ssh_options_to_list(options: t.Union[dict[str, t.Union[int, str]], dict[str, str]]) -> list[str]:

    

    return list(itertools.chain.from_iterable(

        ('-o', f'{key}={value}') for key, value in sorted(options.items())

    ))





def ssh_options_to_str(options: t.Union[dict[str, t.Union[int, str]], dict[str, str]]) -> str:

    

    return shlex.join(ssh_options_to_list(options))





def run_ssh_command(

    args: EnvironmentConfig,

    ssh: SshConnectionDetail,

    options: t.Optional[dict[str, t.Union[str, int]]] = None,

    cli_args: list[str] = None,

    command: t.Optional[str] = None,

) -> SshProcess:

    

    cmd = create_ssh_command(ssh, options, cli_args, command)

    env = common_environment()



    cmd_show = shlex.join(cmd)

    display.info('Run background command: %s' % cmd_show, verbosity=1, truncate=True)



    if args.explain:

        process = SshProcess(None)

    else:

        process = SshProcess(subprocess.Popen(cmd, env=env, bufsize=-1,                                       

                                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE))



    return process





def create_ssh_port_forwards(

    args: EnvironmentConfig,

    ssh: SshConnectionDetail,

    forwards: list[tuple[str, int]],

) -> SshProcess:

    

    options: dict[str, t.Union[str, int]] = dict(

        LogLevel='INFO',                                                                                               

        ControlPath='none',                                                                                           

    )



    cli_args = []



    for forward_host, forward_port in forwards:

        cli_args.extend(['-R', ':'.join([str(0), forward_host, str(forward_port)])])



    process = run_ssh_command(args, ssh, options, cli_args)

    process.pending_forwards = forwards



    return process





def create_ssh_port_redirects(

    args: EnvironmentConfig,

    ssh: SshConnectionDetail,

    redirects: list[tuple[int, str, int]],

) -> SshProcess:

    

    options: dict[str, t.Union[str, int]] = {}

    cli_args = []



    for bind_port, target_host, target_port in redirects:

        cli_args.extend(['-R', ':'.join([str(bind_port), target_host, str(target_port)])])



    process = run_ssh_command(args, ssh, options, cli_args)



    return process





def generate_ssh_inventory(ssh_connections: list[SshConnectionDetail]) -> str:

    

    inventory = dict(

        all=dict(

            hosts=dict((ssh.name, exclude_none_values(dict(

                ansible_host=ssh.host,

                ansible_port=ssh.port,

                ansible_user=ssh.user,

                ansible_ssh_private_key_file=os.path.abspath(ssh.identity_file),

                ansible_connection='ssh',

                ansible_pipelining='yes',

                ansible_python_interpreter=ssh.python_interpreter,

                ansible_shell_type=ssh.shell_type,

                ansible_ssh_extra_args=ssh_options_to_str(dict(UserKnownHostsFile='/dev/null', **ssh.options)),                                       

                ansible_ssh_host_key_checking='no',

            ))) for ssh in ssh_connections),

        ),

    )



    inventory_text = json.dumps(inventory, indent=4, sort_keys=True)



    display.info('>>> SSH Inventory\n%s' % inventory_text, verbosity=3)



    return inventory_text

