                       



                                                     

                                                                                            



from __future__ import annotations





DOCUMENTATION = """
---
module: git
author:
    - "Ansible Core Team"
    - "Michael DeHaan"
version_added: "0.0.1"
short_description: Deploy software (or files) from git checkouts
description:
    - Manage I(git) checkouts of repositories to deploy files or software.
extends_documentation_fragment: action_common_attributes
options:
    repo:
        description:
            - git, SSH, or HTTP(S) protocol address of the git repository.
            - Avoid embedding usernames and passwords within Git repository URLs.
              This practice is insecure and can lead to unauthorized access to your repositories.
              For secure authentication, configure SSH keys (recommended) or use a credential helper.
              See Git documentation on SSH keys/credential helpers for instructions.
        type: str
        required: true
        aliases: [ name ]
    dest:
        description:
            - The path of where the repository should be checked out. This
              is equivalent to C(git clone [repo_url] [directory]). The repository
              named in O(repo) is not appended to this path and the destination directory must be empty. This
              parameter is required, unless O(clone) is set to V(false).
        type: path
        required: true
    version:
        description:
            - What version of the repository to check out. This can be
              the literal string V(HEAD), a branch name, a tag name.
              It can also be a I(SHA-1) hash, in which case O(refspec) needs
              to be specified if the given revision is not already available.
        type: str
        default: "HEAD"
    accept_hostkey:
        description:
            - Will ensure or not that C(-o StrictHostKeyChecking=no) is present as an ssh option.
            - Be aware that this disables a protection against MITM attacks.
            - Those using OpenSSH >= 7.5 might want to use O(accept_newhostkey) or set O(ssh_opts) to V(StrictHostKeyChecking=accept-new)
              instead, it does not remove the MITM issue but it does restrict it to the first attempt.
        type: bool
        default: 'no'
        version_added: "1.5"
    accept_newhostkey:
        description:
            - As of OpenSSH 7.5, C(-o StrictHostKeyChecking=accept-new) can be
              used which is safer and will only accepts host keys which are
              not present or are the same. If V(true), ensure that
              C(-o StrictHostKeyChecking=accept-new) is present as an ssh option.
        type: bool
        default: 'no'
        version_added: "2.12"
    ssh_opts:
        description:
            - Options git will pass to ssh when used as protocol, it works via C(git)'s
              E(GIT_SSH)/E(GIT_SSH_COMMAND) environment variables.
            - For older versions it appends E(GIT_SSH_OPTS) (specific to this module) to the
              variables above or via a wrapper script.
            - Other options can add to this list, like O(key_file) and O(accept_hostkey).
            - An example value could be C(-o StrictHostKeyChecking=no) (although this particular
              option is better set by O(accept_hostkey)).
            - The module ensures that C(BatchMode=yes) is always present to avoid prompts.
        type: str
        version_added: "1.5"

    key_file:
        description:
            - Specify an optional private key file path, on the target host, to use for the checkout.
            - This ensures C(IdentitiesOnly=yes) is present in O(ssh_opts).
        type: path
        version_added: "1.5"
    reference:
        description:
            - Reference repository (see C(git clone --reference ...)).
        type: str
        version_added: "1.4"
    remote:
        description:
            - Name of the remote.
        type: str
        default: "origin"
    refspec:
        description:
            - Add an additional refspec to be fetched.
              If version is set to a I(SHA-1) not reachable from any branch
              or tag, this option may be necessary to specify the ref containing
              the I(SHA-1).
              Uses the same syntax as the C(git fetch) command.
              An example value could be "refs/meta/config".
        type: str
        version_added: "1.9"
    force:
        description:
            - If V(true), any modified files in the working
              repository will be discarded.  Prior to 0.7, this was always
              V(true) and could not be disabled.  Prior to 1.9, the default was
              V(true).
        type: bool
        default: 'no'
        version_added: "0.7"
    depth:
        description:
            - Create a shallow clone with a history truncated to the specified
              number or revisions. The minimum possible value is V(1), otherwise
              ignored. Needs I(git>=1.9.1) to work correctly.
        type: int
        version_added: "1.2"
    clone:
        description:
            - If V(false), do not clone the repository even if it does not exist locally.
        type: bool
        default: 'yes'
        version_added: "1.9"
    update:
        description:
            - If V(false), do not retrieve new revisions from the origin repository.
            - Operations like archive will work on the existing (old) repository and might
              not respond to changes to the options version or remote.
        type: bool
        default: 'yes'
        version_added: "1.2"
    executable:
        description:
            - Path to git executable to use. If not supplied,
              the normal mechanism for resolving binary paths will be used.
        type: path
        version_added: "1.4"
    bare:
        description:
            - If V(true), repository will be created as a bare repo, otherwise
              it will be a standard repo with a workspace.
        type: bool
        default: 'no'
        version_added: "1.4"
    umask:
        description:
            - The umask to set before doing any checkouts, or any other
              repository maintenance.
        type: raw
        version_added: "2.2"

    recursive:
        description:
            - If V(false), repository will be cloned without the C(--recursive)
              option, skipping sub-modules.
        type: bool
        default: 'yes'
        version_added: "1.6"

    single_branch:
        description:
            - Clone only the history leading to the tip of the specified revision.
        type: bool
        default: 'no'
        version_added: '2.11'

    track_submodules:
        description:
            - If V(true), submodules will track the latest commit on their
              master branch (or other branch specified in C(.gitmodules)).  If
              V(false), submodules will be kept at the revision specified by the
              main project. This is equivalent to specifying the C(--remote) flag
              to git submodule update.
        type: bool
        default: 'no'
        version_added: "1.8"

    verify_commit:
        description:
            - If V(true), when cloning or checking out a O(version) verify the
              signature of a GPG signed commit. This requires git version>=2.1.0
              to be installed. The commit MUST be signed and the public key MUST
              be present in the GPG keyring.
        type: bool
        default: 'no'
        version_added: "2.0"

    archive:
        description:
            - Specify archive file path with extension. If specified, creates an
              archive file of the specified format containing the tree structure
              for the source tree.
              Allowed archive formats ["zip", "tar.gz", "tar", "tgz"].
            - This will clone and perform git archive from local directory as not
              all git servers support git archive.
        type: path
        version_added: "2.4"

    archive_prefix:
        description:
            - Specify a prefix to add to each file path in archive. Requires O(archive) to be specified.
        version_added: "2.10"
        type: str

    separate_git_dir:
        description:
            - The path to place the cloned repository. If specified, Git repository
              can be separated from working tree.
        type: path
        version_added: "2.7"

    gpg_allowlist:
        description:
           - A list of trusted GPG fingerprints to compare to the fingerprint of the
             GPG-signed commit.
           - Only used when O(verify_commit=yes).
           - Use of this feature requires Git 2.6+ due to its reliance on git's C(--raw) flag to C(verify-commit) and C(verify-tag).
           - Alias O(gpg_allowlist) is added in version 2.17.
           - Alias O(gpg_whitelist) is deprecated and will be removed in version 2.21.
        type: list
        elements: str
        default: []
        aliases: [ gpg_whitelist ]
        version_added: "2.9"

requirements:
    - git>=1.7.1 (the command line tool)
attributes:
    check_mode:
        support: full
    diff_mode:
        support: full
    platform:
        platforms: posix
notes:
    - "If the task seems to be hanging, first verify remote host is in C(known_hosts).
      SSH will prompt user to authorize the first contact with a remote host.  To avoid this prompt,
      one solution is to use the option accept_hostkey. Another solution is to
      add the remote host public key in C(/etc/ssh/ssh_known_hosts) before calling
      the git module, with the following command: C(ssh-keyscan -H remote_host.com >> /etc/ssh/ssh_known_hosts)."
"""



EXAMPLES = """
- name: Git checkout
  ansible.builtin.git:
    repo: 'https://github.com/ansible/ansible.git'
    dest: /tmp/checkout
    version: release-0.22

- name: Read-write git checkout from github
  ansible.builtin.git:
    repo: git@github.com:ansible/ansible.git
    dest: /tmp/checkout

- name: Just ensuring the repo checkout exists
  ansible.builtin.git:
    repo: 'https://github.com/ansible/ansible.git'
    dest: /tmp/checkout
    update: no

- name: Just get information about the repository whether or not it has already been cloned locally
  ansible.builtin.git:
    repo: git@github.com:ansible/ansible.git
    dest: /tmp/checkout
    clone: no
    update: no

- name: Checkout a github repo and use refspec to fetch all pull requests
  ansible.builtin.git:
    repo: 'https://github.com/ansible/ansible.git'
    dest: /tmp/checkout
    refspec: '+refs/pull/*:refs/heads/*'

- name: Create git archive from repo
  ansible.builtin.git:
    repo: git@github.com:ansible/ansible.git
    dest: /tmp/checkout
    archive: /tmp/ansible.zip

- name: Clone a repo with separate git directory
  ansible.builtin.git:
    repo: 'https://github.com/ansible/ansible.git'
    dest: /tmp/checkout
    separate_git_dir: /tmp/repo

- name: Example clone of a single branch
  ansible.builtin.git:
    repo: git@github.com:ansible/ansible.git
    dest: /tmp/checkout
    single_branch: yes
    version: master

- name: Avoid hanging when http(s) password is missing
  ansible.builtin.git:
    repo: 'https://github.com/ansible/ansible.git'
    dest: /tmp/checkout
  environment:
    GIT_TERMINAL_PROMPT: 0 # reports "terminal prompts disabled" on missing password
    # or GIT_ASKPASS: /bin/true # for git before version 2.3.0, reports "Authentication failed" on missing password
"""



RETURN = """
after:
    description: Last commit revision of the repository retrieved during the update.
    returned: success
    type: str
    sample: 4c020102a9cd6fe908c9a4a326a38f972f63a903
before:
    description: Commit revision before the repository was updated, "null" for new repository.
    returned: success
    type: str
    sample: 67c04ebe40a003bda0efb34eacfb93b0cafdf628
remote_url_changed:
    description: Contains True or False whether or not the remote URL was changed.
    returned: success
    type: bool
    sample: True
git_dir_now:
    description: Contains the new path of .git directory if it is changed.
    returned: success
    type: str
    sample: /path/to/new/git/dir
git_dir_before:
    description: Contains the original path of .git directory if it is changed.
    returned: success
    type: str
    sample: /path/to/old/git/dir
"""



import filecmp

import os

import re

import shlex

import stat

import sys

import shutil

import tempfile

from ansible.module_utils.compat.version import LooseVersion



from ansible.module_utils.common.text.converters import to_native, to_text

from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.common.locale import get_best_parsable_locale

from ansible.module_utils.common.process import get_bin_path





def relocate_repo(module, result, repo_dir, old_repo_dir, worktree_dir):

    if os.path.exists(repo_dir):

        module.fail_json(msg='Separate-git-dir path %s already exists.' % repo_dir)

    if worktree_dir:

        dot_git_file_path = os.path.join(worktree_dir, '.git')

        try:

            shutil.move(old_repo_dir, repo_dir)

            with open(dot_git_file_path, 'w') as dot_git_file:

                dot_git_file.write('gitdir: %s' % repo_dir)

            result['git_dir_before'] = old_repo_dir

            result['git_dir_now'] = repo_dir

        except OSError as ex:

                                                            

            if os.path.exists(repo_dir):

                shutil.move(repo_dir, old_repo_dir)

            raise Exception('Unable to move git dir.') from ex





def head_splitter(headfile, remote, module=None, fail_on_error=False):

    

                                                              



    res = None

    if os.path.exists(headfile):

        rawdata = None

        try:

            with open(headfile, 'r') as f:

                rawdata = f.readline()

        except Exception:

            if fail_on_error and module:

                module.fail_json(msg="Unable to read %s" % headfile)

        if rawdata:

            try:

                rawdata = rawdata.replace('refs/remotes/%s' % remote, '', 1)

                refparts = rawdata.split(' ')

                newref = refparts[-1]

                nrefparts = newref.split('/', 2)

                res = nrefparts[-1].rstrip('\n')

            except Exception:

                if fail_on_error and module:

                    module.fail_json(msg="Unable to split head from '%s'" % rawdata)

    return res





def unfrackgitpath(path):

    if path is None:

        return None



                                    

    return os.path.normpath(os.path.realpath(os.path.expanduser(os.path.expandvars(path))))





def get_submodule_update_params(module, git_path, cwd):

                                                                 

                                                                  

                                    



    params = []



                                                     

    cmd = "%s submodule update --help" % (git_path)

    rc, stdout, stderr = module.run_command(cmd, cwd=cwd)

    lines = stderr.split('\n')

    update_line = None

    for line in lines:

        if 'git submodule [--quiet] update ' in line:

            update_line = line

    if update_line:

        update_line = update_line.replace('[', '')

        update_line = update_line.replace(']', '')

        update_line = update_line.replace('|', ' ')

        parts = shlex.split(update_line)

        for part in parts:

            if part.startswith('--'):

                part = part.replace('--', '')

                params.append(part)



    return params





def write_ssh_wrapper(module):

    

    try:

                                                                    

                                                                  

        if os.access(module.tmpdir, os.W_OK | os.R_OK | os.X_OK):

            fd, wrapper_path = tempfile.mkstemp(prefix=module.tmpdir + '/')

        else:

            raise OSError

    except OSError:

        fd, wrapper_path = tempfile.mkstemp()



                                                         

    template = """#!/bin/sh
%s $GIT_SSH_OPTS "$@"
""" % os.environ.get('GIT_SSH', os.environ.get('GIT_SSH_COMMAND', 'ssh'))



              

    with os.fdopen(fd, 'w') as fh:

        fh.write(template)



                 

    st = os.stat(wrapper_path)

    os.chmod(wrapper_path, st.st_mode | stat.S_IEXEC)



    module.debug('Wrote temp git ssh wrapper (%s): %s' % (wrapper_path, template))



                                       

    module.add_cleanup_file(path=wrapper_path)



    return wrapper_path





def set_git_ssh_env(key_file, ssh_opts, git_version, module):

    



                                                                 

    if ssh_opts is None:

        ssh_opts = os.environ.get('GIT_SSH_OPTS', '')

    else:

        ssh_opts = os.environ.get('GIT_SSH_OPTS', '') + ' ' + ssh_opts



                        

    accept_key = "StrictHostKeyChecking=no"

    if module.params['accept_hostkey'] and accept_key not in ssh_opts:

        ssh_opts += " -o %s" % accept_key



                   

    force_batch = 'BatchMode=yes'

    if force_batch not in ssh_opts:

        ssh_opts += ' -o %s' % (force_batch)



                        

    if key_file:

        key_opt = '-i %s' % key_file

        if key_opt not in ssh_opts:

            ssh_opts += '  %s' % key_opt



        ikey = 'IdentitiesOnly=yes'

        if ikey not in ssh_opts:

            ssh_opts += ' -o %s' % ikey



                                                              

                                     

                                                                                    

    if git_version is not None and git_version < LooseVersion('2.3.0'):

                            

        os.environ["GIT_SSH_OPTS"] = ssh_opts



                                                                            

        wrapper = write_ssh_wrapper(module)



                                                                                    

        os.environ['GIT_SSH'] = wrapper

    else:

                                                         

        full_cmd = os.environ.get('GIT_SSH', os.environ.get('GIT_SSH_COMMAND', 'ssh'))

        if ssh_opts:

            full_cmd += ' ' + ssh_opts

                                                     

        os.environ["GIT_SSH_COMMAND"] = full_cmd





def get_version(module, git_path, dest, ref="HEAD"):

    



    cmd = "%s rev-parse %s" % (git_path, ref)

    rc, stdout, stderr = module.run_command(cmd, cwd=dest)

    sha = to_native(stdout).rstrip('\n')

    return sha





def ssh_supports_acceptnewhostkey(module):

    try:

        ssh_path = get_bin_path('ssh')

    except ValueError as err:

        module.fail_json(

            msg='Remote host is missing ssh command, so you cannot '

            'use acceptnewhostkey option.', details=to_text(err))

    supports_acceptnewhostkey = True

    cmd = [ssh_path, '-o', 'StrictHostKeyChecking=accept-new', '-V']

    rc, stdout, stderr = module.run_command(cmd)

    if rc != 0:

        supports_acceptnewhostkey = False

    return supports_acceptnewhostkey





def get_submodule_versions(git_path, module, dest, version='HEAD'):

    cmd = [git_path, 'submodule', 'foreach', git_path, 'rev-parse', version]

    (rc, out, err) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        module.fail_json(

            msg='Unable to determine hashes of submodules',

            stdout=out,

            stderr=err,

            rc=rc)

    submodules = {}

    subm_name = None

    for line in out.splitlines():

        if line.startswith("Entering '"):

            subm_name = line[10:-1]

        elif len(line.strip()) == 40:

            if subm_name is None:

                module.fail_json()

            submodules[subm_name] = line.strip()

            subm_name = None

        else:

            module.fail_json(msg='Unable to parse submodule hash line: %s' % line.strip())

    if subm_name is not None:

        module.fail_json(msg='Unable to find hash for submodule: %s' % subm_name)



    return submodules





def clone(git_path, module, repo, dest, remote, depth, version, bare,

          reference, refspec, git_version_used, verify_commit, separate_git_dir, result, gpg_allowlist, single_branch):

    

    dest_dirname = os.path.dirname(dest)

    try:

        os.makedirs(dest_dirname)

    except Exception:

        pass

    cmd = [git_path, 'clone']



    if bare:

        cmd.append('--bare')

    else:

        cmd.extend(['--origin', remote])



    is_branch_or_tag = is_remote_branch(git_path, module, dest, repo, version) or is_remote_tag(git_path, module, dest, repo, version)

    if depth:

        if version == 'HEAD' or refspec:

            cmd.extend(['--depth', str(depth)])

        elif is_branch_or_tag:

            cmd.extend(['--depth', str(depth)])

            cmd.extend(['--branch', version])

        else:

                                                                                   

            module.warn("Ignoring depth argument. "

                        "Shallow clones are only available for "

                        "HEAD, branches, tags or in combination with refspec.")

    if reference:

        cmd.extend(['--reference', str(reference)])



    if single_branch:

        if git_version_used is None:

            module.fail_json(msg='Cannot find git executable at %s' % git_path)



        if git_version_used < LooseVersion('1.7.10'):

            module.warn("git version '%s' is too old to use 'single-branch'. Ignoring." % git_version_used)

        else:

            cmd.append("--single-branch")



            if is_branch_or_tag:

                cmd.extend(['--branch', version])



    needs_separate_git_dir_fallback = False

    if separate_git_dir:

        if git_version_used is None:

            module.fail_json(msg='Cannot find git executable at %s' % git_path)

        if git_version_used < LooseVersion('1.7.5'):

                                                                                  

            needs_separate_git_dir_fallback = True

        else:

            cmd.append('--separate-git-dir=%s' % separate_git_dir)



    cmd.extend([repo, dest])

    module.run_command(cmd, check_rc=True, cwd=dest_dirname)

    if needs_separate_git_dir_fallback:

        relocate_repo(module, result, separate_git_dir, os.path.join(dest, ".git"), dest)



    if bare and remote != 'origin':

        module.run_command([git_path, 'remote', 'add', remote, repo], check_rc=True, cwd=dest)



    if refspec:

        cmd = [git_path, 'fetch']

        if depth:

            cmd.extend(['--depth', str(depth)])

        cmd.extend([remote, refspec])

        module.run_command(cmd, check_rc=True, cwd=dest)



    if verify_commit:

        verify_commit_sign(git_path, module, dest, version, gpg_allowlist)





def has_local_mods(module, git_path, dest, bare):

    if bare:

        return False



    cmd = "%s status --porcelain" % (git_path)

    rc, stdout, stderr = module.run_command(cmd, cwd=dest)

    lines = stdout.splitlines()

    lines = list(filter(lambda c: not re.search('^\\?\\?.*$', c), lines))



    return len(lines) > 0





def reset(git_path, module, dest):

    

    cmd = "%s reset --hard HEAD" % (git_path,)

    return module.run_command(cmd, check_rc=True, cwd=dest)





def get_diff(module, git_path, dest, repo, remote, depth, bare, before, after):

    

    if before is None:

        return {'prepared': '>> Newly checked out %s' % after}

    elif before != after:

                                                                         

        git_version_used = git_version(git_path, module)

        fetch(git_path, module, repo, dest, after, remote, depth, bare, '', git_version_used)

        cmd = '%s diff %s %s' % (git_path, before, after)

        (rc, out, err) = module.run_command(cmd, cwd=dest)

        if rc == 0 and out:

            return {'prepared': out}

        elif rc == 0:

            return {'prepared': '>> No visual differences between %s and %s' % (before, after)}

        elif err:

            return {'prepared': '>> Failed to get proper diff between %s and %s:\n>> %s' % (before, after, err)}

        else:

            return {'prepared': '>> Failed to get proper diff between %s and %s' % (before, after)}

    return {}





def get_remote_head(git_path, module, dest, version, remote, bare):

    cloning = False

    cwd = None

    tag = False

    if remote == module.params['repo']:

        cloning = True

    elif remote == 'file://' + os.path.expanduser(module.params['repo']):

        cloning = True

    else:

        cwd = dest

    if version == 'HEAD':

        if cloning:

                                                                  

            cmd = '%s ls-remote %s -h HEAD' % (git_path, remote)

        else:

            head_branch = get_head_branch(git_path, module, dest, remote, bare)

            cmd = '%s ls-remote %s -h refs/heads/%s' % (git_path, remote, head_branch)

    elif is_remote_branch(git_path, module, dest, remote, version):

        cmd = '%s ls-remote %s -h refs/heads/%s' % (git_path, remote, version)

    elif is_remote_tag(git_path, module, dest, remote, version):

        tag = True

        cmd = '%s ls-remote %s -t refs/tags/%s*' % (git_path, remote, version)

    else:

                                                              

                                                    

        return version

    (rc, out, err) = module.run_command(cmd, check_rc=True, cwd=cwd)

    if len(out) < 1:

        module.fail_json(msg="Could not determine remote revision for %s" % version, stdout=out, stderr=err, rc=rc)



    out = to_native(out)



    if tag:

                                                                

        for tag in out.split('\n'):

            if tag.endswith(version + '^{}'):

                out = tag

                break

            elif tag.endswith(version):

                out = tag



    rev = out.split()[0]

    return rev





def is_remote_tag(git_path, module, dest, remote, version):

    cmd = '%s ls-remote %s -t refs/tags/%s' % (git_path, remote, version)

    (rc, out, err) = module.run_command(cmd, check_rc=True, cwd=dest)

    if to_native(version, errors='surrogate_or_strict') in out:

        return True

    else:

        return False





def get_branches(git_path, module, dest):

    branches = []

    cmd = '%s branch --no-color -a' % (git_path,)

    (rc, out, err) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        module.fail_json(msg="Could not determine branch data - received %s" % out, stdout=out, stderr=err)

    for line in out.split('\n'):

        if line.strip():

            branches.append(line.strip())

    return branches





def get_annotated_tags(git_path, module, dest):

    tags = []

    cmd = [git_path, 'for-each-ref', 'refs/tags/', '--format', '%(objecttype):%(refname:short)']

    (rc, out, err) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        module.fail_json(msg="Could not determine tag data - received %s" % out, stdout=out, stderr=err)

    for line in to_native(out).split('\n'):

        if line.strip():

            tagtype, tagname = line.strip().split(':')

            if tagtype == 'tag':

                tags.append(tagname)

    return tags





def is_remote_branch(git_path, module, dest, remote, version):

    cmd = '%s ls-remote %s -h refs/heads/%s' % (git_path, remote, version)

    (rc, out, err) = module.run_command(cmd, check_rc=True, cwd=dest)

    if to_native(version, errors='surrogate_or_strict') in out:

        return True

    else:

        return False





def is_local_branch(git_path, module, dest, branch):

    branches = get_branches(git_path, module, dest)

    lbranch = '%s' % branch

    if lbranch in branches:

        return True

    elif '* %s' % branch in branches:

        return True

    else:

        return False





def is_not_a_branch(git_path, module, dest):

    branches = get_branches(git_path, module, dest)

    for branch in branches:

        if branch.startswith('* ') and ('no branch' in branch or 'detached from' in branch or 'detached at' in branch):

            return True

    return False





def get_repo_path(dest, bare):

    if bare:

        repo_path = dest

    else:

        repo_path = os.path.join(dest, '.git')

                                                                                                                                                          

                           

    if os.path.isfile(repo_path):

        with open(repo_path, 'r') as gitfile:

            data = gitfile.read()

        ref_prefix, gitdir = data.rstrip().split('gitdir: ', 1)

        if ref_prefix:

            raise ValueError('.git file has invalid git dir reference format')



                                                                        

        if os.path.isabs(gitdir):

            repo_path = gitdir

        else:

                                                                          

            repo_path = os.path.join(dest, gitdir)

        if not os.path.isdir(repo_path):

            raise ValueError('%s is not a directory' % repo_path)

    return repo_path





def get_head_branch(git_path, module, dest, remote, bare=False):

    

    try:

        repo_path = get_repo_path(dest, bare)

    except (OSError, ValueError) as ex:

                            

                                                                          

        module.fail_json(

            msg='Current repo does not have a valid reference to a '

            'separate Git dir or it refers to the invalid path',

            details=str(ex),

            exception=ex,

        )

                                                

                                                                           

                                                        

    headfile = os.path.join(repo_path, "HEAD")

    if is_not_a_branch(git_path, module, dest):

        headfile = os.path.join(repo_path, 'refs', 'remotes', remote, 'HEAD')

    branch = head_splitter(headfile, remote, module=module, fail_on_error=True)

    return branch





def get_remote_url(git_path, module, dest, remote):

    

    command = [git_path, 'ls-remote', '--get-url', remote]

    (rc, out, err) = module.run_command(command, cwd=dest)

    if rc != 0:

                                                            

                                                          

        return None

    return to_native(out).rstrip('\n')





def set_remote_url(git_path, module, repo, dest, remote):

    

                                          

    remote_url = get_remote_url(git_path, module, dest, remote)

    if remote_url == repo or unfrackgitpath(remote_url) == unfrackgitpath(repo):

        return False



    command = [git_path, 'remote', 'set-url', remote, repo]

    (rc, out, err) = module.run_command(command, cwd=dest)

    if rc != 0:

        label = "set a new url %s for %s" % (repo, remote)

        module.fail_json(msg="Failed to %s: %s %s" % (label, out, err))



                                                                      

                                                                       

    return remote_url is not None





def fetch(git_path, module, repo, dest, version, remote, depth, bare, refspec, git_version_used, force=False):

    

    set_remote_url(git_path, module, repo, dest, remote)

    commands = []



    fetch_str = 'download remote objects and refs'

    fetch_cmd = [git_path, 'fetch']



    refspecs = []

    if depth:

                                                                       

                             

        currenthead = get_head_branch(git_path, module, dest, remote)

        if refspec:

            refspecs.append(refspec)

        elif version == 'HEAD':

            refspecs.append(currenthead)

        elif is_remote_branch(git_path, module, dest, repo, version):

            if currenthead != version:

                                                                       

                                              

                                                                                     

                refspecs.append('+refs/heads/%s:refs/heads/%s' % (version, version))

            refspecs.append('+refs/heads/%s:refs/remotes/%s/%s' % (version, remote, version))

        elif is_remote_tag(git_path, module, dest, repo, version):

            refspecs.append('+refs/tags/' + version + ':refs/tags/' + version)

        if refspecs:

                                                                          

                                         

                                                                                   

                     

            fetch_cmd.extend(['--depth', str(depth)])



    if not depth or not refspecs:

                                                          

                                                                                                 

        if bare:

            refspecs = ['+refs/heads/*:refs/heads/*', '+refs/tags/*:refs/tags/*']

        else:

                                         

            if git_version_used is not None and git_version_used >= LooseVersion('1.9'):

                fetch_cmd.append('--tags')

            else:

                                                                                            

                commands.append((fetch_str, fetch_cmd + [remote]))

                refspecs = ['+refs/tags/*:refs/tags/*']

        if refspec:

            refspecs.append(refspec)



    if force:

        fetch_cmd.append('--force')



    fetch_cmd.extend([remote])



    commands.append((fetch_str, fetch_cmd + refspecs))



    for (label, command) in commands:

        (rc, out, err) = module.run_command(command, cwd=dest)

        if rc != 0:

            module.fail_json(msg="Failed to %s: %s %s" % (label, out, err), cmd=command)





def submodules_fetch(git_path, module, remote, track_submodules, dest):

    changed = False



    if not os.path.exists(os.path.join(dest, '.gitmodules')):

                       

        return changed



    gitmodules_file = open(os.path.join(dest, '.gitmodules'), 'r')

    for line in gitmodules_file:

                                  

        if not changed and line.strip().startswith('path'):

            path = line.split('=', 1)[1].strip()

                                              

            if not os.path.exists(os.path.join(dest, path, '.git')):

                changed = True



                                           

    if not changed:

                       

        begin = get_submodule_versions(git_path, module, dest)

        cmd = [git_path, 'submodule', 'foreach', git_path, 'fetch']

        (rc, out, err) = module.run_command(cmd, check_rc=True, cwd=dest)

        if rc != 0:

            module.fail_json(msg="Failed to fetch submodules: %s" % out + err)



        if track_submodules:

                                            

                                                    

            version = 'master'

            after = get_submodule_versions(git_path, module, dest, '%s/%s' % (remote, version))

            if begin != after:

                changed = True

        else:

                                                            

            cmd = [git_path, 'submodule', 'status']

            (rc, out, err) = module.run_command(cmd, check_rc=True, cwd=dest)

            if rc != 0:

                module.fail_json(msg='Failed to retrieve submodule status: %s' % out + err)

            for line in out.splitlines():

                if line[0] != ' ':

                    changed = True

                    break

    return changed





def submodule_update(git_path, module, dest, track_submodules, force=False):

    



                                    

    params = get_submodule_update_params(module, git_path, dest)



                                                           

    if not os.path.exists(os.path.join(dest, '.gitmodules')):

        return (0, '', '')

    cmd = [git_path, 'submodule', 'sync']

    (rc, out, err) = module.run_command(cmd, check_rc=True, cwd=dest)

    if 'remote' in params and track_submodules:

        cmd = [git_path, 'submodule', 'update', '--init', '--recursive', '--remote']

    else:

        cmd = [git_path, 'submodule', 'update', '--init', '--recursive']

    if force:

        cmd.append('--force')

    (rc, out, err) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        module.fail_json(msg="Failed to init/update submodules: %s" % out + err)

    return (rc, out, err)





def set_remote_branch(git_path, module, dest, remote, version, depth):

    



    branchref = "+refs/heads/%s:refs/heads/%s" % (version, version)

    branchref += ' +refs/heads/%s:refs/remotes/%s/%s' % (version, remote, version)

    cmd = "%s fetch --depth=%s %s %s" % (git_path, depth, remote, branchref)

    (rc, out, err) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        module.fail_json(msg="Failed to fetch branch from remote: %s" % version, stdout=out, stderr=err, rc=rc)





def switch_version(git_path, module, dest, remote, version, verify_commit, depth, gpg_allowlist):

    cmd = ''

    if version == 'HEAD':

        branch = get_head_branch(git_path, module, dest, remote)

        (rc, out, err) = module.run_command("%s checkout --force %s" % (git_path, branch), cwd=dest)

        if rc != 0:

            module.fail_json(msg="Failed to checkout branch %s" % branch,

                             stdout=out, stderr=err, rc=rc)

        cmd = "%s reset --hard %s/%s --" % (git_path, remote, branch)

    else:

                                                                              

        if is_remote_branch(git_path, module, dest, remote, version):

            if depth and not is_local_branch(git_path, module, dest, version):

                                                                        

                                                          

                                                                          

                set_remote_branch(git_path, module, dest, remote, version, depth)

            if not is_local_branch(git_path, module, dest, version):

                cmd = "%s checkout --track -b %s %s/%s" % (git_path, version, remote, version)

            else:

                (rc, out, err) = module.run_command("%s checkout --force %s" % (git_path, version), cwd=dest)

                if rc != 0:

                    module.fail_json(msg="Failed to checkout branch %s" % version, stdout=out, stderr=err, rc=rc)

                cmd = "%s reset --hard %s/%s" % (git_path, remote, version)

        else:

            cmd = "%s checkout --force %s" % (git_path, version)

    (rc, out1, err1) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        if version != 'HEAD':

            module.fail_json(msg="Failed to checkout %s" % (version),

                             stdout=out1, stderr=err1, rc=rc, cmd=cmd)

        else:

            module.fail_json(msg="Failed to checkout branch %s" % (branch),

                             stdout=out1, stderr=err1, rc=rc, cmd=cmd)



    if verify_commit:

        verify_commit_sign(git_path, module, dest, version, gpg_allowlist)



    return (rc, out1, err1)





def verify_commit_sign(git_path, module, dest, version, gpg_allowlist):

    if version in get_annotated_tags(git_path, module, dest):

        git_sub = "verify-tag"

    else:

        git_sub = "verify-commit"

    cmd = "%s %s %s" % (git_path, git_sub, version)

    if gpg_allowlist:

        cmd += " --raw"

    (rc, out, err) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        module.fail_json(msg='Failed to verify GPG signature of commit/tag "%s"' % version, stdout=out, stderr=err, rc=rc)

    if gpg_allowlist:

        fingerprint = get_gpg_fingerprint(err)

        if fingerprint not in gpg_allowlist:

            module.fail_json(msg='The gpg_allowlist does not include the public key "%s" for this commit' % fingerprint, stdout=out, stderr=err, rc=rc)

    return (rc, out, err)





def get_gpg_fingerprint(output):

    

    for line in output.splitlines():

        data = line.split()

        if data[1] != 'VALIDSIG':

            continue



                                                                            

        data_id = 11 if len(data) == 11 else 2

        return data[data_id]





def git_version(git_path, module):

    

    cmd = "%s --version" % git_path

    (rc, out, err) = module.run_command(cmd)

    if rc != 0:

                                                                               

                                                          

        return None

    rematch = re.search('git version (.*)$', to_native(out))

    if not rematch:

        return None

    return LooseVersion(rematch.groups()[0])





def git_archive(git_path, module, dest, archive, archive_fmt, archive_prefix, version):

    

    cmd = [git_path, 'archive', '--format', archive_fmt, '--output', archive, version]

    if archive_prefix is not None:

        cmd.insert(-1, '--prefix')

        cmd.insert(-1, archive_prefix)

    (rc, out, err) = module.run_command(cmd, cwd=dest)

    if rc != 0:

        module.fail_json(msg="Failed to perform archive operation",

                         details="Git archive command failed to create "

                                 "archive %s using %s directory."

                                 "Error: %s" % (archive, dest, err))

    return rc, out, err





def create_archive(git_path, module, dest, archive, archive_prefix, version, repo, result):

    

    all_archive_fmt = {'.zip': 'zip', '.gz': 'tar.gz', '.tar': 'tar',

                       '.tgz': 'tgz'}

    dummy, archive_ext = os.path.splitext(archive)

    archive_fmt = all_archive_fmt.get(archive_ext, None)

    if archive_fmt is None:

        module.fail_json(msg="Unable to get file extension from "

                             "archive file name : %s" % archive,

                         details="Please specify archive as filename with "

                                 "extension. File extension can be one "

                                 "of ['tar', 'tar.gz', 'zip', 'tgz']")



    repo_name = repo.split("/")[-1].replace(".git", "")



    if os.path.exists(archive):

                                                                                

                              

                                                                          

        tempdir = tempfile.mkdtemp()

        new_archive_dest = os.path.join(tempdir, repo_name)

        new_archive = new_archive_dest + '.' + archive_fmt

        git_archive(git_path, module, dest, new_archive, archive_fmt, archive_prefix, version)



                                                                  

        if filecmp.cmp(new_archive, archive):

            result.update(changed=False)

                                    

            try:

                shutil.rmtree(tempdir)

            except OSError:

                pass

        else:

            try:

                shutil.move(new_archive, archive)

                shutil.rmtree(tempdir)

                result.update(changed=True)

            except OSError as e:

                module.fail_json(msg="Failed to move %s to %s" %

                                     (new_archive, archive),

                                 details=u"Error occurred while moving : %s"

                                         % to_text(e))

    else:

                                              

        git_archive(git_path, module, dest, archive, archive_fmt, archive_prefix, version)

        result.update(changed=True)



                                             





def main():

    module = AnsibleModule(

        argument_spec=dict(

            dest=dict(type='path'),

            repo=dict(required=True, aliases=['name']),

            version=dict(default='HEAD'),

            remote=dict(default='origin'),

            refspec=dict(default=None),

            reference=dict(default=None),

            force=dict(default='no', type='bool'),

            depth=dict(default=None, type='int'),

            clone=dict(default='yes', type='bool'),

            update=dict(default='yes', type='bool'),

            verify_commit=dict(default='no', type='bool'),

            gpg_allowlist=dict(

                default=[], type='list', aliases=['gpg_whitelist'], elements='str',

                deprecated_aliases=[

                    dict(

                        name='gpg_whitelist',

                        version='2.21',

                        collection_name='ansible.builtin',

                    )

                ],

            ),

            accept_hostkey=dict(default='no', type='bool'),

            accept_newhostkey=dict(default='no', type='bool'),

            key_file=dict(default=None, type='path', required=False),

            ssh_opts=dict(default=None, required=False),

            executable=dict(default=None, type='path'),

            bare=dict(default='no', type='bool'),

            recursive=dict(default='yes', type='bool'),

            single_branch=dict(default=False, type='bool'),

            track_submodules=dict(default='no', type='bool'),

            umask=dict(default=None, type='raw'),

            archive=dict(type='path'),

            archive_prefix=dict(),

            separate_git_dir=dict(type='path'),

        ),

        mutually_exclusive=[('separate_git_dir', 'bare'), ('accept_hostkey', 'accept_newhostkey')],

        required_by={'archive_prefix': ['archive']},

        supports_check_mode=True

    )



    dest = module.params['dest']

    repo = module.params['repo']

    version = module.params['version']

    remote = module.params['remote']

    refspec = module.params['refspec']

    force = module.params['force']

    depth = module.params['depth']

    update = module.params['update']

    allow_clone = module.params['clone']

    bare = module.params['bare']

    verify_commit = module.params['verify_commit']

    gpg_allowlist = module.params['gpg_allowlist']

    reference = module.params['reference']

    single_branch = module.params['single_branch']

    git_path = module.params['executable'] or module.get_bin_path('git', True)

    key_file = module.params['key_file']

    ssh_opts = module.params['ssh_opts']

    umask = module.params['umask']

    archive = module.params['archive']

    archive_prefix = module.params['archive_prefix']

    separate_git_dir = module.params['separate_git_dir']



    result = dict(changed=False)



    if module.params['accept_hostkey']:

        if ssh_opts is not None:

            if ("-o StrictHostKeyChecking=no" not in ssh_opts) and ("-o StrictHostKeyChecking=accept-new" not in ssh_opts):

                ssh_opts += " -o StrictHostKeyChecking=no"

        else:

            ssh_opts = "-o StrictHostKeyChecking=no"



    if module.params['accept_newhostkey']:

        if not ssh_supports_acceptnewhostkey(module):

            module.warn("Your ssh client does not support accept_newhostkey option, therefore it cannot be used.")

        else:

            if ssh_opts is not None:

                if ("-o StrictHostKeyChecking=no" not in ssh_opts) and ("-o StrictHostKeyChecking=accept-new" not in ssh_opts):

                    ssh_opts += " -o StrictHostKeyChecking=accept-new"

            else:

                ssh_opts = "-o StrictHostKeyChecking=accept-new"



                                                           

    if umask is not None:

        if not isinstance(umask, str):

            module.fail_json(msg="umask must be defined as a quoted octal integer")

        try:

            umask = int(umask, 8)

        except Exception:

            module.fail_json(msg="umask must be an octal integer",

                             details=to_text(sys.exc_info()[1]))

        os.umask(umask)



                                                                                    

                                  

    if os.path.expanduser(repo).startswith('/'):

        repo = 'file://' + os.path.expanduser(repo)



                                                                              

                        

    locale = get_best_parsable_locale(module)

    module.run_command_environ_update = dict(LANG=locale, LC_ALL=locale, LC_MESSAGES=locale, LC_CTYPE=locale, LANGUAGE=locale)



    if separate_git_dir:

        separate_git_dir = os.path.realpath(separate_git_dir)



    gitconfig = None

    if not dest and allow_clone:

        module.fail_json(msg="the destination directory must be specified unless clone=no")

    elif dest:

        dest = os.path.abspath(dest)

        try:

            repo_path = get_repo_path(dest, bare)

            if separate_git_dir and os.path.exists(repo_path) and separate_git_dir != repo_path:

                result['changed'] = True

                if not module.check_mode:

                    relocate_repo(module, result, separate_git_dir, repo_path, dest)

                    repo_path = separate_git_dir

        except (OSError, ValueError) as ex:

                                

                                                                              

            module.fail_json(

                msg='Current repo does not have a valid reference to a '

                'separate Git dir or it refers to the invalid path',

                details=str(ex),

                exception=ex,

            )

        gitconfig = os.path.join(repo_path, 'config')



                                                

    git_version_used = git_version(git_path, module)



                                                                                                   

    set_git_ssh_env(key_file, ssh_opts, git_version_used, module)



    if depth is not None and git_version_used is not None and git_version_used < LooseVersion('1.9.1'):

        module.warn("git version is too old to fully support the depth argument. Falling back to full checkouts.")

        depth = None



    recursive = module.params['recursive']

    track_submodules = module.params['track_submodules']



    result.update(before=None)



    local_mods = False

    if (dest and not os.path.exists(gitconfig)) or (not dest and not allow_clone):

                                                                        

                                                             

                                         

                                           

        if module.check_mode or not allow_clone:

            remote_head = get_remote_head(git_path, module, dest, version, repo, bare)

            result.update(changed=True, after=remote_head)

            if module._diff:

                diff = get_diff(module, git_path, dest, repo, remote, depth, bare, result['before'], result['after'])

                if diff:

                    result['diff'] = diff

            module.exit_json(**result)

                                         

        clone(git_path, module, repo, dest, remote, depth, version, bare, reference,

              refspec, git_version_used, verify_commit, separate_git_dir, result, gpg_allowlist, single_branch)

    elif not update:

                                                                  

                                                                

                    

        result['before'] = get_version(module, git_path, dest)

        result.update(after=result['before'])

        if archive:

                                                                 

                                                                              

            if module.check_mode:

                result.update(changed=True)

                module.exit_json(**result)



            create_archive(git_path, module, dest, archive, archive_prefix, version, repo, result)



        module.exit_json(**result)

    else:

                        

        local_mods = has_local_mods(module, git_path, dest, bare)

        result['before'] = get_version(module, git_path, dest)

        if local_mods:

                                                            

            if not force:

                module.fail_json(msg="Local modifications exist in the destination: " + dest + " (force=no).", **result)

                                                        

            if not module.check_mode:

                reset(git_path, module, dest)

                result.update(changed=True, msg='Local modifications exist in the destination: ' + dest)



                                                

        if module.check_mode:

            remote_url = get_remote_url(git_path, module, dest, remote)

            remote_url_changed = remote_url and remote_url != repo and unfrackgitpath(remote_url) != unfrackgitpath(repo)

        else:

            remote_url_changed = set_remote_url(git_path, module, repo, dest, remote)

        result.update(remote_url_changed=remote_url_changed)



        if module.check_mode:

            remote_head = get_remote_head(git_path, module, dest, version, remote, bare)

            result.update(changed=(result['before'] != remote_head or remote_url_changed), after=remote_head)

                                                                                         

            if module._diff:

                diff = get_diff(module, git_path, dest, repo, remote, depth, bare, result['before'], result['after'])

                if diff:

                    result['diff'] = diff

            module.exit_json(**result)

        else:

            fetch(git_path, module, repo, dest, version, remote, depth, bare, refspec, git_version_used, force=force)



        result['after'] = get_version(module, git_path, dest)



                                                       

                                              

    if not bare:

        switch_version(git_path, module, dest, remote, version, verify_commit, depth, gpg_allowlist)



                          

    submodules_updated = False

    if recursive and not bare:

        submodules_updated = submodules_fetch(git_path, module, remote, track_submodules, dest)

        if submodules_updated:

            result.update(submodules_changed=submodules_updated)



            if module.check_mode:

                result.update(changed=True, after=remote_head)

                module.exit_json(**result)



                                         

            submodule_update(git_path, module, dest, track_submodules, force=force)



                                      

    result['after'] = get_version(module, git_path, dest)



    if result['before'] != result['after'] or local_mods or submodules_updated or remote_url_changed:

        result.update(changed=True)

        if module._diff:

            diff = get_diff(module, git_path, dest, repo, remote, depth, bare, result['before'], result['after'])

            if diff:

                result['diff'] = diff



    if archive:

                                                             

                                                                          

        if module.check_mode:

            result.update(changed=True)

            module.exit_json(**result)



        create_archive(git_path, module, dest, archive, archive_prefix, version, repo, result)



    module.exit_json(**result)





if __name__ == '__main__':

    main()

