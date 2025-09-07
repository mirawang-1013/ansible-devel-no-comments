

                                                       

                                                                                            



from __future__ import annotations





DOCUMENTATION = r"""
---
module: known_hosts
short_description: Add or remove a host from the C(known_hosts) file
description:
   - The M(ansible.builtin.known_hosts) module lets you add or remove host keys from the C(known_hosts) file.
   - Starting at Ansible 2.2, multiple entries per host are allowed, but only one for each key type supported by ssh.
     This is useful if you're going to want to use the M(ansible.builtin.git) module over ssh, for example.
   - If you have a very large number of host keys to manage, you will find the M(ansible.builtin.template) module more useful.
version_added: "1.9"
options:
  name:
    aliases: [ 'host' ]
    description:
      - The host to add or remove (must match a host specified in key). It will be converted to lowercase so that C(ssh-keygen) can find it.
      - Must match with <hostname> or <ip> present in key attribute.
      - For custom SSH port, O(name) needs to specify port as well. See example section.
    type: str
    required: true
  key:
    description:
      - The SSH public host key, as a string.
      - Required if O(state=present), optional when O(state=absent), in which case all keys for the host are removed.
      - The key must be in the right format for SSH (see sshd(8), section "SSH_KNOWN_HOSTS FILE FORMAT").
      - Specifically, the key should not match the format that is found in an SSH pubkey file, but should rather have the hostname prepended to a
        line that includes the pubkey, the same way that it would appear in the known_hosts file. The value prepended to the line must also match
        the value of the name parameter.
      - Should be of format C(<hostname[,IP]> ssh-rsa <pubkey>).
      - For custom SSH port, O(key) needs to specify port as well. See example section.
    type: str
  path:
    description:
      - The known_hosts file to edit.
      - The known_hosts file will be created if needed. The rest of the path must exist prior to running the module.
    default: "~/.ssh/known_hosts"
    type: path
  hash_host:
    description:
      - Hash the hostname in the known_hosts file.
    type: bool
    default: "no"
    version_added: "2.3"
  state:
    description:
      - V(present) to add host keys.
      - V(absent) to remove host keys.
    choices: [ "absent", "present" ]
    default: "present"
    type: str
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
  platform:
    platforms: posix
extends_documentation_fragment:
  - action_common_attributes
author:
- Matthew Vernon (@mcv21)
"""



EXAMPLES = r"""
- name: Tell the host about our servers it might want to ssh to
  ansible.builtin.known_hosts:
    path: /etc/ssh/ssh_known_hosts
    name: foo.com.invalid
    key: "{{ lookup('ansible.builtin.file', 'pubkeys/foo.com.invalid') }}"

- name: Another way to call known_hosts
  ansible.builtin.known_hosts:
    name: host1.example.com   # or 10.9.8.77
    key: host1.example.com,10.9.8.77 ssh-rsa ASDeararAIUHI324324  # some key gibberish
    path: /etc/ssh/ssh_known_hosts
    state: present

- name: Add host with custom SSH port
  ansible.builtin.known_hosts:
    name: '[host1.example.com]:2222'
    key: '[host1.example.com]:2222 ssh-rsa ASDeararAIUHI324324' # some key gibberish
    path: /etc/ssh/ssh_known_hosts
    state: present
"""



                                                                            

       

 

           

           

                                                            

                                             

                                                                      

                                                                               

                                              



import base64

import copy

import hashlib

import hmac

import os

import os.path

import re

import tempfile



from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.common.text.converters import to_bytes, to_native





def enforce_state(module, params):

    



    results = dict(changed=False)

    host = params["name"].lower()

    key = params.get("key", None)

    path = params.get("path")

    hash_host = params.get("hash_host")

    state = params.get("state")

                                

    sshkeygen = module.get_bin_path("ssh-keygen", True)



    if not key and state != "absent":

        module.fail_json(msg="No key specified when adding a host")



    if key and hash_host:

        key = hash_host_key(host, key)



                                                                 

    if key and not key.endswith('\n'):

        key += '\n'



    sanity_check(module, host, key, sshkeygen)



    found, replace_or_add, found_line = search_for_host_key(module, host, key, path, sshkeygen)



    results['diff'] = compute_diff(path, found_line, replace_or_add, state, key)



                                                          

                                                    

    if state == 'absent' and not found_line and key:

        return results



                                                            

                                        

                                      

                                                                             

         

    if module.check_mode:

        results['changed'] = replace_or_add or (state == "present") != found

        module.exit_json(**results)



                      



                                                         

    if found and not key and state == "absent":

        module.run_command([sshkeygen, '-R', host, '-f', path], check_rc=True)

        results['changed'] = True



                                          

    if replace_or_add or found != (state == "present"):

        try:

            inf = open(path, "r")

        except FileNotFoundError:

            inf = None

        except OSError as ex:

            raise Exception(f"Failed to read {path!r}.") from ex

        try:

            with tempfile.NamedTemporaryFile(mode='w+', dir=os.path.dirname(path), delete=False) as outf:

                if inf is not None:

                    for line_number, line in enumerate(inf):

                        if found_line == (line_number + 1) and (replace_or_add or state == 'absent'):

                            continue                                     

                        outf.write(line)

                    inf.close()

                if state == 'present':

                    outf.write(key)

        except OSError as ex:

            raise Exception(f"Failed to write to file {path!r}.") from ex

        else:

            module.atomic_move(outf.name, path)



        results['changed'] = True



    return results





def sanity_check(module, host, key, sshkeygen):

    

                                                                                

    if not key:

        return

                                                                    

                                                                      

                                                                          



                                                           

                                                                  



    if re.search(r'\S+(\s+)?,(\s+)?', host):

        module.fail_json(msg="Comma separated list of names is not supported. "

                             "Please pass a single name to lookup in the known_hosts file.")



    with tempfile.NamedTemporaryFile(mode='w+') as outf:

        try:

            outf.write(key)

            outf.flush()

        except OSError as ex:

            raise Exception(f"Failed to write to temporary file {outf.name!r}.") from ex



        sshkeygen_command = [sshkeygen, '-F', host, '-f', outf.name]

        rc, stdout, stderr = module.run_command(sshkeygen_command)



    if stdout == '':                  

        module.fail_json(msg="Host parameter does not match hashed host field in supplied key")





def search_for_host_key(module, host, key, path, sshkeygen):

    

    if os.path.exists(path) is False:

        return False, False, None



    sshkeygen_command = [sshkeygen, '-F', host, '-f', path]



                                                                         

                                                             

    rc, stdout, stderr = module.run_command(sshkeygen_command, check_rc=False)

    if stdout == '' and stderr == '' and (rc == 0 or rc == 1):

        return False, False, None                                   

    if rc != 0:                        

        module.fail_json(msg="ssh-keygen failed (rc=%d, stdout='%s',stderr='%s')" % (rc, stdout, stderr))



                                                                                

    if not key:

        return True, False, None



    lines = stdout.split('\n')

    new_key = normalize_known_hosts_key(key)



    for lnum, l in enumerate(lines):

        if l == '':

            continue

        elif l[0] == '#':                                                                             

            try:

                                                                                                

                                                                                  

                found_line = int(re.search(r'found: line (\d+)', l).group(1))

            except IndexError:

                module.fail_json(msg="failed to parse output of ssh-keygen for line number: '%s'" % l)

        else:

            found_key = normalize_known_hosts_key(l)



            if 'options' in found_key and found_key['options'][:15] == '@cert-authority':

                if new_key == found_key:                 

                    return True, False, found_line                                             

            elif 'options' in found_key and found_key['options'][:7] == '@revoke':

                if new_key == found_key:                 

                    return True, False, found_line                                             

            else:

                if new_key['host'][:3] == '|1|' and found_key['host'][:3] == '|1|':                                             

                    new_key['host'] = found_key['host']

                if new_key == found_key:                 

                    return True, False, found_line                                             

                elif new_key['type'] == found_key['type']:                                               

                    return True, True, found_line



                                                           

    return True, True, None





def hash_host_key(host, key):

    hmac_key = os.urandom(20)

    hashed_host = hmac.new(hmac_key, to_bytes(host), hashlib.sha1).digest()

    parts = key.strip().split()

                                                                                

    i = 1 if parts[0][0] == '@' else 0

    parts[i] = '|1|%s|%s' % (to_native(base64.b64encode(hmac_key)), to_native(base64.b64encode(hashed_host)))

    return ' '.join(parts)





def normalize_known_hosts_key(key):

    

    key = key.strip()                         

    k = key.split()

    d = dict()

                                                                       

    if k[0][0] == '@':

        d['options'] = k[0]

        d['host'] = k[1]

        d['type'] = k[2]

        d['key'] = k[3]

    else:

        d['host'] = k[0]

        d['type'] = k[1]

        d['key'] = k[2]

    return d





def compute_diff(path, found_line, replace_or_add, state, key):

    diff = {

        'before_header': path,

        'after_header': path,

        'before': '',

        'after': '',

    }

    try:

        inf = open(path, "r")

    except FileNotFoundError:

        diff['before_header'] = '/dev/null'

    except OSError:

        pass

    else:

        diff['before'] = inf.read()

        inf.close()

    lines = diff['before'].splitlines(1)

    if (replace_or_add or state == 'absent') and found_line is not None and 1 <= found_line <= len(lines):

        del lines[found_line - 1]

    if state == 'present' and (replace_or_add or found_line is None):

        lines.append(key)

    diff['after'] = ''.join(lines)

    return diff





def main():



    module = AnsibleModule(

        argument_spec=dict(

            name=dict(required=True, type='str', aliases=['host']),

            key=dict(required=False, type='str', no_log=False),

            path=dict(default="~/.ssh/known_hosts", type='path'),

            hash_host=dict(required=False, type='bool', default=False),

            state=dict(default='present', choices=['absent', 'present']),

        ),

        supports_check_mode=True

    )



                                                             

    results = copy.copy(module.params)

    results.update(enforce_state(module, module.params))

    module.exit_json(**results)





if __name__ == '__main__':

    main()

