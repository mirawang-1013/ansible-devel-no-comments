                                                                     

                                                             

                                                                                                          



from __future__ import annotations



import copy

import json

import sys

import typing as t



                                                                           

                                                             

_PY_MIN = (3, 9)



if sys.version_info < _PY_MIN:

    print(json.dumps(dict(

        failed=True,

        msg=f"Ansible requires Python {'.'.join(map(str, _PY_MIN))} or newer on the target. "

            f"Current version: {''.join(sys.version.splitlines())}",

    )))

    sys.exit(1)



                                                 

                                                                   

                                            



import __main__

import atexit

import dataclasses as _dataclasses

import errno

import grp

import fcntl

import locale

import os

import pwd

import platform

import re

import select

import selectors

import shlex

import shutil

import stat

import subprocess

import tempfile

import time

import traceback



from collections.abc import (

    KeysView,

    Mapping,

    MutableMapping,

    Sequence,

    MutableSequence,

    Set,

    MutableSet,

)

from functools import reduce



try:

    import syslog

    HAS_SYSLOG = True

except ImportError:

    HAS_SYSLOG = False



_UNSET = t.cast(t.Any, object())



try:

    from systemd import journal, daemon as systemd_daemon

                                                        

                                                                      

                                                  

    has_journal = hasattr(journal, 'sendv') and systemd_daemon.booted()

except (ImportError, AttributeError):

                                                                           

    has_journal = False



HAVE_SELINUX = False

try:

    from ansible.module_utils.compat import selinux

    HAVE_SELINUX = True

except ImportError:

    pass



                                 

NoneType = type(None)



from ._internal import _traceback, _errors, _debugging, _deprecator, _messages



from .common.text.converters import (

    to_native,

    to_bytes,

    to_text,

    jsonify,

    container_to_bytes as json_dict_unicode_to_bytes,

    container_to_text as json_dict_bytes_to_unicode,

)



from ansible.module_utils.common.arg_spec import ModuleArgumentSpecValidator



from ansible.module_utils.common.text.formatters import (

    lenient_lowercase,

    bytes_to_human,

    human_to_bytes,

    SIZE_RANGES,

)



from ansible.module_utils.common import json as _common_json



import hashlib





def _get_available_hash_algorithms():

    

    algorithms = {}

    for algorithm_name in hashlib.algorithms_available:

        algorithm_func = getattr(hashlib, algorithm_name, None)

        if algorithm_func:

            try:

                                                                        

                                                                             

                                                                 

                algorithm_func()

            except Exception:

                pass

            else:

                algorithms[algorithm_name] = algorithm_func



    return algorithms





AVAILABLE_HASH_ALGORITHMS = _get_available_hash_algorithms()



from ansible.module_utils.common import json as _json

from ansible.module_utils.common.locale import get_best_parsable_locale

from ansible.module_utils.common.process import get_bin_path

from ansible.module_utils.common.file import (

    _PERM_BITS as PERM_BITS,

    _DEFAULT_PERM as DEFAULT_PERM,

    is_executable,

    format_attributes,

    get_flags_from_attributes,

    FILE_ATTRIBUTES,

    S_IXANY,

    S_IRWU_RWG_RWO,

)

from ansible.module_utils.common.sys_info import (

    get_distribution,

    get_distribution_version,

    get_platform_subclass,

)

from ansible.module_utils.common.parameters import (

    env_fallback,

    remove_values,

    sanitize_keys,

    DEFAULT_TYPE_VALIDATORS,

    PASS_VARS,

    PASS_BOOLS,

)



from ansible.module_utils.errors import AnsibleFallbackNotFound, AnsibleValidationErrorMultiple, UnsupportedError

from ansible.module_utils.common.validation import (

    check_missing_parameters,

    safe_eval,

)

from ansible.module_utils.common._utils import get_all_subclasses as _get_all_subclasses

from ansible.module_utils.parsing.convert_bool import BOOLEANS, BOOLEANS_FALSE, BOOLEANS_TRUE, boolean

from ansible.module_utils.common.warnings import (

    deprecate,

    error_as_warning,

    get_deprecations,

    get_warnings,

    warn,

)



                                                                           

                                                                               

SEQUENCETYPE = frozenset, KeysView, Sequence



PASSWORD_MATCH = re.compile(r'^(?:.+[-_\s])?pass(?:[-_\s]?(?:word|phrase|wrd|wd)?)(?:[-_\s].+)?$', re.I)



imap = map



                                                                      

                                                                          

                                                                            

                                      

_ANSIBLE_ARGS: bytes | None = None

_ANSIBLE_PROFILE: str | None = None

_PARSED_MODULE_ARGS: dict[str, t.Any] | None = None





FILE_COMMON_ARGUMENTS = dict(

                                                                                                   

                                                                                     

                                 

    mode=dict(type='raw'),

    owner=dict(type='str'),

    group=dict(type='str'),

    seuser=dict(type='str'),

    serole=dict(type='str'),

    selevel=dict(type='str'),

    setype=dict(type='str'),

    attributes=dict(type='str', aliases=['attr']),

    unsafe_writes=dict(type='bool', default=False, fallback=(env_fallback, ['ANSIBLE_UNSAFE_WRITES'])),                                                       

)



PASSWD_ARG_RE = re.compile(r'^[-]{0,2}pass[-]?(word|wd)?')



                                      

MODE_OPERATOR_RE = re.compile(r'[+=-]')

USERS_RE = re.compile(r'^[ugo]+$')

PERMS_RE = re.compile(r'^[rwxXstugo]*$')





 

                      

 



def get_platform():

    

    return platform.system()



                          





 

              

 



def load_platform_subclass(cls, *args, **kwargs):

    

    platform_cls = get_platform_subclass(cls)

    return super(cls, platform_cls).__new__(platform_cls)





def get_all_subclasses(cls):

    

    return list(_get_all_subclasses(cls))





                  





def heuristic_log_sanitize(data, no_log_values=None):

    

                        

                                                                  

                                                                       

                 



                                                

                                            

                                       

                                                                   

                

                                                                     

    data = to_native(data)



    output = []

    begin = len(data)

    prev_begin = begin

    sep = 1

    while sep:

                                            

        try:

            end = data.rindex('@', 0, begin)

        except ValueError:

                                               

            output.insert(0, data[0:begin])

            break



                                              

        sep = None

        sep_search_end = end

        while not sep:

                                         

            try:

                begin = data.rindex('://', 0, sep_search_end)

            except ValueError:

                                                                      

                                    

                begin = 0

                                  

            try:

                sep = data.index(':', begin + 3, end)

            except ValueError:

                                        

                if begin == 0:

                                                                      

                                                      

                    output.insert(0, data[0:prev_begin])

                    break

                                                                         

                sep_search_end = begin

                continue

        if sep:

                                            

            output.insert(0, data[end:prev_begin])

            output.insert(0, '********')

            output.insert(0, data[begin:sep + 1])

            prev_begin = begin



    output = ''.join(output)

    if no_log_values:

        output = remove_values(output, no_log_values)

    return output





def _load_params():

    

    global _ANSIBLE_ARGS, _ANSIBLE_PROFILE



    if _ANSIBLE_ARGS is None:

        _ANSIBLE_ARGS, _ANSIBLE_PROFILE = _debugging.load_params()



    buffer = _ANSIBLE_ARGS

    profile = _ANSIBLE_PROFILE



    if not profile:

        raise Exception("No serialization profile was specified.")



    try:

        decoder = _json.get_module_decoder(profile, _json.Direction.CONTROLLER_TO_MODULE)

        params = json.loads(buffer.decode(), cls=decoder)

    except Exception as ex:

        raise Exception("Failed to decode JSON module parameters.") from ex



    if (ansible_module_args := params.get('ANSIBLE_MODULE_ARGS', _UNSET)) is _UNSET:

        raise Exception("ANSIBLE_MODULE_ARGS not provided.")



    global _PARSED_MODULE_ARGS



    _PARSED_MODULE_ARGS = copy.deepcopy(ansible_module_args)                                                                



    return ansible_module_args





def missing_required_lib(library, reason=None, url=None):

    hostname = platform.node()

    msg = "Failed to import the required Python library (%s) on %s's Python %s." % (library, hostname, sys.executable)

    if reason:

        msg += " This is required %s." % reason

    if url:

        msg += " See %s for more info." % url



    msg += (" Please read the module documentation and install it in the appropriate location."

            " If the required library is installed, but Ansible is using the wrong Python interpreter,"

            " please consult the documentation on ansible_python_interpreter")

    return msg





class AnsibleModule(object):

    def __init__(self, argument_spec, bypass_checks=False, no_log=False,

                 mutually_exclusive=None, required_together=None,

                 required_one_of=None, add_file_common_args=False,

                 supports_check_mode=False, required_if=None, required_by=None):



        



        self._name = os.path.basename(__file__)                                                   

        self.argument_spec = argument_spec

        self.supports_check_mode = supports_check_mode

        self.check_mode = False

        self.bypass_checks = bypass_checks

        self.no_log = no_log



        self.mutually_exclusive = mutually_exclusive

        self.required_together = required_together

        self.required_one_of = required_one_of

        self.required_if = required_if

        self.required_by = required_by

        self.cleanup_files = []

        self._debug = False

        self._diff = False

        self._socket_path = None

        self._shell = None

        self._syslog_facility = 'LOG_USER'

        self._verbosity = 0

                                                                     

                                

        self.run_command_environ_update = {}

        self._clean = {}



        self.aliases = {}

        self._legal_inputs = []

        self._options_context = list()

        self._tmpdir = None



        if add_file_common_args:

            for k, v in FILE_COMMON_ARGUMENTS.items():

                if k not in self.argument_spec:

                    self.argument_spec[k] = v



                                                           

        self.no_log_values = set()



                                                                          

                                                                      

        self._check_locale()



        self._load_params()

        self._set_internal_properties()



        self.validator = ModuleArgumentSpecValidator(self.argument_spec,

                                                     self.mutually_exclusive,

                                                     self.required_together,

                                                     self.required_one_of,

                                                     self.required_if,

                                                     self.required_by,

                                                     )



        self.validation_result = self.validator.validate(self.params)

        self.params.update(self.validation_result.validated_parameters)

        self.no_log_values.update(self.validation_result._no_log_values)

        self.aliases.update(self.validation_result._aliases)



        try:

            error = self.validation_result.errors[0]

            if isinstance(error, UnsupportedError) and self._ignore_unknown_opts:

                error = None

        except IndexError:

            error = None



                                                        

        if error:

            msg = self.validation_result.errors.msg

            if isinstance(error, UnsupportedError):

                msg = "Unsupported parameters for ({name}) {kind}: {msg}".format(name=self._name, kind='module', msg=msg)



            self.fail_json(msg=msg)



        if self.check_mode and not self.supports_check_mode:

            self.exit_json(skipped=True, msg="remote module (%s) does not support check mode" % self._name)



                                                   

        self._CHECK_ARGUMENT_TYPES_DISPATCHER = DEFAULT_TYPE_VALIDATORS



        if not self.no_log:

            self._log_invocation()



                               

        self._selinux_enabled = None

        self._selinux_mls_enabled = None

        self._selinux_initial_context = None



                                                           

        self._set_cwd()



    @property

    def tmpdir(self):

                                                                  

                                                                      

                                                                             

        if self._tmpdir is None:

            basedir = None



            if self._remote_tmp is not None:

                basedir = os.path.expanduser(os.path.expandvars(self._remote_tmp))



            if basedir is not None and not os.path.exists(basedir):

                try:

                    os.makedirs(basedir, mode=0o700)

                except OSError as ex:

                    self.error_as_warning(

                        msg=f"Unable to use {basedir!r} as temporary directory, falling back to system default.",

                        exception=ex,

                    )

                    basedir = None

                else:

                    self.warn("Module remote_tmp %s did not exist and was "

                              "created with a mode of 0700, this may cause"

                              " issues when running as another user. To "

                              "avoid this, create the remote_tmp dir with "

                              "the correct permissions manually" % basedir)



            basefile = "ansible-moduletmp-%s-" % time.time()

            try:

                tmpdir = tempfile.mkdtemp(prefix=basefile, dir=basedir)

            except OSError as ex:

                raise Exception(

                    f"Failed to create remote module tmp path at dir {basedir!r} "

                    f"with prefix {basefile!r}.",

                ) from ex

            if not self._keep_remote_files:

                atexit.register(shutil.rmtree, tmpdir)

            self._tmpdir = tmpdir



        return self._tmpdir



    def warn(

        self,

        warning: str,

        *,

        help_text: str | None = None,

    ) -> None:

        _skip_stackwalk = True



        warn(

            warning=warning,

            help_text=help_text,

        )



    def error_as_warning(

        self,

        msg: str | None,

        exception: BaseException,

        *,

        help_text: str | None = None,

    ) -> None:

        

        _skip_stackwalk = True



        error_as_warning(

            msg=msg,

            exception=exception,

            help_text=help_text,

        )



    def deprecate(

        self,

        msg: str,

        version: str | None = None,

        date: str | None = None,

        collection_name: str | None = None,

        *,

        deprecator: _messages.PluginInfo | None = None,

        help_text: str | None = None,

    ) -> None:

        

        _skip_stackwalk = True



        deprecate(                                                                                                        

            msg=msg,

            version=version,

            date=date,

            deprecator=_deprecator.get_best_deprecator(deprecator=deprecator, collection_name=collection_name),

            help_text=help_text,

        )



    def load_file_common_arguments(self, params, path=None):

        



        if path is None:

            path = params.get('path', params.get('dest', None))

        if path is None:

            return {}

        else:

            path = os.path.expanduser(os.path.expandvars(path))



        b_path = to_bytes(path, errors='surrogate_or_strict')

                                                                  

                                                    

        if params.get('follow', False) and os.path.islink(b_path):

            b_path = os.path.realpath(b_path)

            path = to_native(b_path)



        mode = params.get('mode', None)

        owner = params.get('owner', None)

        group = params.get('group', None)



                                 

        seuser = params.get('seuser', None)

        serole = params.get('serole', None)

        setype = params.get('setype', None)

        selevel = params.get('selevel', None)

        secontext = [seuser, serole, setype]



        if self.selinux_mls_enabled():

            secontext.append(selevel)



        default_secontext = self.selinux_default_context(path)

        for i in range(len(default_secontext)):

            if i is not None and secontext[i] == '_default':

                secontext[i] = default_secontext[i]



        attributes = params.get('attributes', None)

        return dict(

            path=path, mode=mode, owner=owner, group=group,

            seuser=seuser, serole=serole, setype=setype,

            selevel=selevel, secontext=secontext, attributes=attributes,

        )



                                                     

                                                       

                                                            

                                                          

                               



    def selinux_mls_enabled(self):

        if self._selinux_mls_enabled is None:

            self._selinux_mls_enabled = HAVE_SELINUX and selinux.is_selinux_mls_enabled() == 1



        return self._selinux_mls_enabled



    def selinux_enabled(self):

        if self._selinux_enabled is None:

            self._selinux_enabled = HAVE_SELINUX and selinux.is_selinux_enabled() == 1



        return self._selinux_enabled



                                                             

    def selinux_initial_context(self):

        if self._selinux_initial_context is None:

            self._selinux_initial_context = [None, None, None]

            if self.selinux_mls_enabled():

                self._selinux_initial_context.append(None)



        return self._selinux_initial_context



                                                                 

    def selinux_default_context(self, path, mode=0):

        context = self.selinux_initial_context()

        if not self.selinux_enabled():

            return context

        try:

            ret = selinux.matchpathcon(to_native(path, errors='surrogate_or_strict'), mode)

        except OSError:

            return context

        if ret[0] == -1:

            return context

                                                                     

                                    

        context = ret[1].split(':', 3)

        return context



    def selinux_context(self, path):

        context = self.selinux_initial_context()

        if not self.selinux_enabled():

            return context

        try:

            ret = selinux.lgetfilecon_raw(to_native(path, errors='surrogate_or_strict'))

        except OSError as ex:

            self.fail_json(path=path, msg='Failed to retrieve selinux context.', exception=ex)

        if ret[0] == -1:

            return context

                                                                     

                                    

        context = ret[1].split(':', 3)

        return context



    def user_and_group(self, path, expand=True):

        b_path = to_bytes(path, errors='surrogate_or_strict')

        if expand:

            b_path = os.path.expanduser(os.path.expandvars(b_path))

        st = os.lstat(b_path)

        uid = st.st_uid

        gid = st.st_gid

        return (uid, gid)



    def find_mount_point(self, path):

        



        b_path = os.path.realpath(to_bytes(os.path.expanduser(os.path.expandvars(path)), errors='surrogate_or_strict'))

        while not os.path.ismount(b_path):

            b_path = os.path.dirname(b_path)



        return to_text(b_path, errors='surrogate_or_strict')



    def is_special_selinux_path(self, path):

        

        try:

            with open('/proc/mounts', 'r') as f:

                mount_data = f.readlines()

        except Exception:

            return (False, None)



        path_mount_point = self.find_mount_point(path)



        for line in mount_data:

            (device, mount_point, fstype, options, rest) = line.split(' ', 4)

            if to_bytes(path_mount_point) == to_bytes(mount_point):

                for fs in self._selinux_special_fs:

                    if fs in fstype:

                        special_context = self.selinux_context(path_mount_point)

                        return (True, special_context)



        return (False, None)



    def set_default_selinux_context(self, path, changed):

        if not self.selinux_enabled():

            return changed

        context = self.selinux_default_context(path)

        return self.set_context_if_different(path, context, False)



    def set_context_if_different(self, path, context, changed, diff=None):



        if not self.selinux_enabled():

            return changed



        if self.check_file_absent_if_check_mode(path):

            return True



        cur_context = self.selinux_context(path)

        new_context = list(cur_context)

                                                         

                                                   



        (is_special_se, sp_context) = self.is_special_selinux_path(path)

        if is_special_se:

            new_context = sp_context

        else:

            for i in range(len(cur_context)):

                if len(context) > i:

                    if context[i] is not None and context[i] != cur_context[i]:

                        new_context[i] = context[i]

                    elif context[i] is None:

                        new_context[i] = cur_context[i]



        if cur_context != new_context:

            if diff is not None:

                if 'before' not in diff:

                    diff['before'] = {}

                diff['before']['secontext'] = cur_context

                if 'after' not in diff:

                    diff['after'] = {}

                diff['after']['secontext'] = new_context



            try:

                if self.check_mode:

                    return True

                rc = selinux.lsetfilecon(to_native(path), ':'.join(new_context))

            except OSError as e:

                self.fail_json(path=path, msg='invalid selinux context: %s' % to_native(e),

                               new_context=new_context, cur_context=cur_context, input_was=context)

            if rc != 0:

                self.fail_json(path=path, msg='set selinux context failed')

            changed = True

        return changed



    def set_owner_if_different(self, path, owner, changed, diff=None, expand=True):



        if owner is None:

            return changed



        b_path = to_bytes(path, errors='surrogate_or_strict')

        if expand:

            b_path = os.path.expanduser(os.path.expandvars(b_path))



        if self.check_file_absent_if_check_mode(b_path):

            return True



        orig_uid, orig_gid = self.user_and_group(b_path, expand)

        try:

            uid = int(owner)

        except ValueError:

            try:

                uid = pwd.getpwnam(owner).pw_uid

            except KeyError:

                path = to_text(b_path)

                self.fail_json(path=path, msg='chown failed: failed to look up user %s' % owner)



        if orig_uid != uid:

            if diff is not None:

                if 'before' not in diff:

                    diff['before'] = {}

                diff['before']['owner'] = orig_uid

                if 'after' not in diff:

                    diff['after'] = {}

                diff['after']['owner'] = uid



            if self.check_mode:

                return True

            try:

                os.lchown(b_path, uid, -1)

            except OSError as ex:

                path = to_text(b_path)

                self.fail_json(path=path, msg='chown failed', exception=ex)

            changed = True

        return changed



    def set_group_if_different(self, path, group, changed, diff=None, expand=True):



        if group is None:

            return changed



        b_path = to_bytes(path, errors='surrogate_or_strict')

        if expand:

            b_path = os.path.expanduser(os.path.expandvars(b_path))



        if self.check_file_absent_if_check_mode(b_path):

            return True



        orig_uid, orig_gid = self.user_and_group(b_path, expand)

        try:

            gid = int(group)

        except ValueError:

            try:

                gid = grp.getgrnam(group).gr_gid

            except KeyError:

                path = to_text(b_path)

                self.fail_json(path=path, msg='chgrp failed: failed to look up group %s' % group)



        if orig_gid != gid:

            if diff is not None:

                if 'before' not in diff:

                    diff['before'] = {}

                diff['before']['group'] = orig_gid

                if 'after' not in diff:

                    diff['after'] = {}

                diff['after']['group'] = gid



            if self.check_mode:

                return True

            try:

                os.lchown(b_path, -1, gid)

            except OSError:

                path = to_text(b_path)

                self.fail_json(path=path, msg='chgrp failed')

            changed = True

        return changed



    def set_mode_if_different(self, path, mode, changed, diff=None, expand=True):



        if mode is None:

            return changed



        b_path = to_bytes(path, errors='surrogate_or_strict')

        if expand:

            b_path = os.path.expanduser(os.path.expandvars(b_path))



        if self.check_file_absent_if_check_mode(b_path):

            return True



        path_stat = os.lstat(b_path)



        if not isinstance(mode, int):

            try:

                mode = int(mode, 8)

            except Exception:

                try:

                    mode = self._symbolic_mode_to_octal(path_stat, mode)

                except Exception as e:

                    path = to_text(b_path)

                    self.fail_json(path=path,

                                   msg="mode must be in octal or symbolic form",

                                   details=to_native(e))



                if mode != stat.S_IMODE(mode):

                                                                                      

                    path = to_text(b_path)

                    self.fail_json(path=path, msg="Invalid mode supplied, only permission info is allowed", details=mode)



        prev_mode = stat.S_IMODE(path_stat.st_mode)



        if prev_mode != mode:



            if diff is not None:

                if 'before' not in diff:

                    diff['before'] = {}

                diff['before']['mode'] = '0%03o' % prev_mode

                if 'after' not in diff:

                    diff['after'] = {}

                diff['after']['mode'] = '0%03o' % mode



            if self.check_mode:

                return True

                                                                                   

                        

            try:

                if hasattr(os, 'lchmod'):

                    os.lchmod(b_path, mode)

                else:

                    if not os.path.islink(b_path):

                        os.chmod(b_path, mode)

                    else:

                                                                        

                                                                           

                                           

                        underlying_stat = os.stat(b_path)

                        os.chmod(b_path, mode)

                        new_underlying_stat = os.stat(b_path)

                        if underlying_stat.st_mode != new_underlying_stat.st_mode:

                            os.chmod(b_path, stat.S_IMODE(underlying_stat.st_mode))

            except OSError as e:

                if os.path.islink(b_path) and e.errno in (

                    errno.EACCES,                                                   

                    errno.EPERM,                                            

                    errno.EROFS,                                          

                ):

                    pass

                elif e.errno in (errno.ENOENT, errno.ELOOP):                                           

                    pass

                else:

                    raise

            except Exception as e:

                path = to_text(b_path)

                self.fail_json(path=path, msg='chmod failed', details=to_native(e))



            path_stat = os.lstat(b_path)

            new_mode = stat.S_IMODE(path_stat.st_mode)



            if new_mode != prev_mode:

                changed = True

        return changed



    def set_attributes_if_different(self, path, attributes, changed, diff=None, expand=True):



        if attributes is None:

            return changed



        b_path = to_bytes(path, errors='surrogate_or_strict')

        if expand:

            b_path = os.path.expanduser(os.path.expandvars(b_path))



        if self.check_file_absent_if_check_mode(b_path):

            return True



        existing = self.get_file_attributes(b_path, include_version=False)



        attr_mod = '='

        if attributes.startswith(('-', '+')):

            attr_mod = attributes[0]

            attributes = attributes[1:]



        if attributes and (existing.get('attr_flags', '') != attributes or attr_mod == '-'):

            attrcmd = self.get_bin_path('chattr')

            if attrcmd:

                attrcmd = [attrcmd, '%s%s' % (attr_mod, attributes), b_path]

                changed = True



                if diff is not None:

                    if 'before' not in diff:

                        diff['before'] = {}

                    diff['before']['attributes'] = existing.get('attr_flags')

                    if 'after' not in diff:

                        diff['after'] = {}

                    diff['after']['attributes'] = '%s%s' % (attr_mod, attributes)



                if not self.check_mode:

                    try:

                        rc, out, err = self.run_command(attrcmd)

                        if rc != 0 or err:

                            raise Exception("Error while setting attributes: %s" % (out + err))

                    except Exception as e:

                        self.fail_json(path=to_text(b_path), msg='chattr failed', details=to_native(e))

        return changed



    def get_file_attributes(self, path, include_version=True):

        output = {}

        attrcmd = self.get_bin_path('lsattr', False)

        if attrcmd:

            flags = '-vd' if include_version else '-d'

            attrcmd = [attrcmd, flags, path]

            try:

                rc, out, err = self.run_command(attrcmd)

                if rc == 0:

                    res = out.split()

                    attr_flags_idx = 0

                    if include_version:

                        attr_flags_idx = 1

                        output['version'] = res[0].strip()

                    output['attr_flags'] = res[attr_flags_idx].replace('-', '').strip()

                    output['attributes'] = format_attributes(output['attr_flags'])

            except Exception:

                pass

        return output



    @classmethod

    def _symbolic_mode_to_octal(cls, path_stat, symbolic_mode):

        



        new_mode = stat.S_IMODE(path_stat.st_mode)



                                      

        for mode in symbolic_mode.split(','):

                                                                     

                              

            permlist = MODE_OPERATOR_RE.split(mode)



                                        

            opers = MODE_OPERATOR_RE.findall(mode)



                                                                          

                                                                     

                                               

            users = permlist.pop(0)

            use_umask = (users == '')

            if users == 'a' or users == '':

                users = 'ugo'



                                                                    

                                                                   

            if not USERS_RE.match(users):

                raise ValueError("bad symbolic permission for mode: %s" % mode)



                                                                              

                                                                   

            for idx, perms in enumerate(permlist):

                                                                          

                if not PERMS_RE.match(perms):

                    raise ValueError("bad symbolic permission for mode: %s" % mode)



                for user in users:

                    mode_to_apply = cls._get_octal_mode_from_symbolic_perms(path_stat, user, perms, use_umask, new_mode)

                    new_mode = cls._apply_operation_to_mode(user, opers[idx], mode_to_apply, new_mode)



        return new_mode



    @staticmethod

    def _apply_operation_to_mode(user, operator, mode_to_apply, current_mode):

        if operator == '=':

            if user == 'u':

                mask = stat.S_IRWXU | stat.S_ISUID

            elif user == 'g':

                mask = stat.S_IRWXG | stat.S_ISGID

            elif user == 'o':

                mask = stat.S_IRWXO | stat.S_ISVTX



                                                                                         

            inverse_mask = mask ^ PERM_BITS

            new_mode = (current_mode & inverse_mask) | mode_to_apply

        elif operator == '+':

            new_mode = current_mode | mode_to_apply

        elif operator == '-':

            new_mode = current_mode - (current_mode & mode_to_apply)

        return new_mode



    @staticmethod

    def _get_octal_mode_from_symbolic_perms(path_stat, user, perms, use_umask, prev_mode=None):

        if prev_mode is None:

            prev_mode = stat.S_IMODE(path_stat.st_mode)

        is_directory = stat.S_ISDIR(path_stat.st_mode)

        has_x_permissions = (prev_mode & S_IXANY) > 0

        apply_X_permission = is_directory or has_x_permissions



                                                                                  

                                                                     

                                                       

        umask = os.umask(0)

        os.umask(umask)

        rev_umask = umask ^ PERM_BITS



                                                  

                                                                  

        if apply_X_permission:

            X_perms = {

                'u': {'X': stat.S_IXUSR},

                'g': {'X': stat.S_IXGRP},

                'o': {'X': stat.S_IXOTH},

            }

        else:

            X_perms = {

                'u': {'X': 0},

                'g': {'X': 0},

                'o': {'X': 0},

            }



        user_perms_to_modes = {

            'u': {

                'r': rev_umask & stat.S_IRUSR if use_umask else stat.S_IRUSR,

                'w': rev_umask & stat.S_IWUSR if use_umask else stat.S_IWUSR,

                'x': rev_umask & stat.S_IXUSR if use_umask else stat.S_IXUSR,

                's': stat.S_ISUID,

                't': 0,

                'u': prev_mode & stat.S_IRWXU,

                'g': (prev_mode & stat.S_IRWXG) << 3,

                'o': (prev_mode & stat.S_IRWXO) << 6},

            'g': {

                'r': rev_umask & stat.S_IRGRP if use_umask else stat.S_IRGRP,

                'w': rev_umask & stat.S_IWGRP if use_umask else stat.S_IWGRP,

                'x': rev_umask & stat.S_IXGRP if use_umask else stat.S_IXGRP,

                's': stat.S_ISGID,

                't': 0,

                'u': (prev_mode & stat.S_IRWXU) >> 3,

                'g': prev_mode & stat.S_IRWXG,

                'o': (prev_mode & stat.S_IRWXO) << 3},

            'o': {

                'r': rev_umask & stat.S_IROTH if use_umask else stat.S_IROTH,

                'w': rev_umask & stat.S_IWOTH if use_umask else stat.S_IWOTH,

                'x': rev_umask & stat.S_IXOTH if use_umask else stat.S_IXOTH,

                's': 0,

                't': stat.S_ISVTX,

                'u': (prev_mode & stat.S_IRWXU) >> 6,

                'g': (prev_mode & stat.S_IRWXG) >> 3,

                'o': prev_mode & stat.S_IRWXO},

        }



                                                 

        for key, value in X_perms.items():

            user_perms_to_modes[key].update(value)



        def or_reduce(mode, perm):

            return mode | user_perms_to_modes[user][perm]



        return reduce(or_reduce, perms, 0)



    def set_fs_attributes_if_different(self, file_args, changed, diff=None, expand=True):

                                                

        changed = self.set_context_if_different(

            file_args['path'], file_args['secontext'], changed, diff

        )

        changed = self.set_owner_if_different(

            file_args['path'], file_args['owner'], changed, diff, expand

        )

        changed = self.set_group_if_different(

            file_args['path'], file_args['group'], changed, diff, expand

        )

        changed = self.set_mode_if_different(

            file_args['path'], file_args['mode'], changed, diff, expand

        )

        changed = self.set_attributes_if_different(

            file_args['path'], file_args['attributes'], changed, diff, expand

        )

        return changed



    def check_file_absent_if_check_mode(self, file_path):

        return self.check_mode and not os.path.exists(file_path)



    def set_directory_attributes_if_different(self, file_args, changed, diff=None, expand=True):

        return self.set_fs_attributes_if_different(file_args, changed, diff, expand)



    def set_file_attributes_if_different(self, file_args, changed, diff=None, expand=True):

        return self.set_fs_attributes_if_different(file_args, changed, diff, expand)



    def add_path_info(self, kwargs):

        



        path = kwargs.get('path', kwargs.get('dest', None))

        if path is None:

            return kwargs

        b_path = to_bytes(path, errors='surrogate_or_strict')

        if os.path.exists(b_path):

            (uid, gid) = self.user_and_group(path)

            kwargs['uid'] = uid

            kwargs['gid'] = gid

            try:

                user = pwd.getpwuid(uid)[0]

            except KeyError:

                user = str(uid)

            try:

                group = grp.getgrgid(gid)[0]

            except KeyError:

                group = str(gid)

            kwargs['owner'] = user

            kwargs['group'] = group

            st = os.lstat(b_path)

            kwargs['mode'] = '0%03o' % stat.S_IMODE(st[stat.ST_MODE])

                                         

            if os.path.islink(b_path):

                kwargs['state'] = 'link'

            elif os.path.isdir(b_path):

                kwargs['state'] = 'directory'

            elif os.stat(b_path).st_nlink > 1:

                kwargs['state'] = 'hard'

            else:

                kwargs['state'] = 'file'

            if self.selinux_enabled():

                kwargs['secontext'] = ':'.join(self.selinux_context(path))

            kwargs['size'] = st[stat.ST_SIZE]

        return kwargs



    def _check_locale(self):

        

        try:

                                                              

                                                                  

            locale.setlocale(locale.LC_ALL, '')

        except locale.Error:

                                                             

                                                                   

                                                                   

            best_locale = get_best_parsable_locale(self)



                                                                                                   

            locale.setlocale(locale.LC_ALL, best_locale)

            os.environ['LANG'] = best_locale

            os.environ['LC_ALL'] = best_locale

            os.environ['LC_MESSAGES'] = best_locale

        except Exception as e:

            self.fail_json(msg="An unknown error was encountered while attempting to validate the locale: %s" % to_native(e))



    def _set_internal_properties(self, argument_spec=None, module_parameters=None):

        if argument_spec is None:

            argument_spec = self.argument_spec

        if module_parameters is None:

            module_parameters = self.params



        for k in PASS_VARS:

                                                                           

            param_key = '_ansible_%s' % k

            if param_key in module_parameters:

                if k in PASS_BOOLS:

                    setattr(self, PASS_VARS[k][0], self.boolean(module_parameters[param_key]))

                else:

                    setattr(self, PASS_VARS[k][0], module_parameters[param_key])



                                                     

                if param_key in self.params:

                    del self.params[param_key]

            else:

                                                 

                if not hasattr(self, PASS_VARS[k][0]):

                    setattr(self, PASS_VARS[k][0], PASS_VARS[k][1])



    def safe_eval(self, value, locals=None, include_exceptions=False):

                                                                                      

        return safe_eval(value, locals, include_exceptions)



    def _load_params(self):

        

                                                           

        self.params = _load_params()



    def _log_to_syslog(self, msg):

        if HAS_SYSLOG:

            try:

                module = 'ansible-%s' % self._name

                facility = getattr(syslog, self._syslog_facility, syslog.LOG_USER)

                syslog.openlog(str(module), 0, facility)

                syslog.syslog(syslog.LOG_INFO, msg)

            except (TypeError, ValueError) as e:

                self.fail_json(

                    msg='Failed to log to syslog (%s). To proceed anyway, '

                        'disable syslog logging by setting no_target_syslog '

                        'to True in your Ansible config.' % to_native(e),

                    msg_to_log=msg,

                )



    def debug(self, msg):

        if self._debug:

            self.log('[debug] %s' % msg)



    def log(self, msg, log_args=None):



        if not self.no_log:



            if log_args is None:

                log_args = dict()



            module = 'ansible-%s' % self._name

            if isinstance(module, bytes):

                module = module.decode('utf-8', 'replace')



                                                  

            if not isinstance(msg, (bytes, str)):

                raise TypeError("msg should be a string (got %s)" % type(msg))



                                                      

                                                         

            if isinstance(msg, bytes):

                journal_msg = msg.decode('utf-8', 'replace')

            else:

                                                               

                journal_msg = msg



            if self._target_log_info:

                journal_msg = ' '.join([self._target_log_info, journal_msg])



                                         

            journal_msg = remove_values(journal_msg, self.no_log_values)



            if has_journal:

                journal_args = [("MODULE", os.path.basename(__file__))]

                for arg in log_args:

                    name, value = (arg.upper(), str(log_args[arg]))

                    if name in (

                        'PRIORITY', 'MESSAGE', 'MESSAGE_ID',

                        'CODE_FILE', 'CODE_LINE', 'CODE_FUNC',

                        'SYSLOG_FACILITY', 'SYSLOG_IDENTIFIER',

                        'SYSLOG_PID',

                    ):

                        name = "_%s" % name

                    journal_args.append((name, value))



                try:

                    if HAS_SYSLOG:

                                                                           

                                                                           

                                                                               

                        facility = getattr(syslog,

                                           self._syslog_facility,

                                           syslog.LOG_USER) >> 3

                        journal.send(MESSAGE=u"%s %s" % (module, journal_msg),

                                     SYSLOG_FACILITY=facility,

                                     **dict(journal_args))

                    else:

                        journal.send(MESSAGE=u"%s %s" % (module, journal_msg),

                                     **dict(journal_args))

                except OSError:

                                                                         

                    self._log_to_syslog(journal_msg)

            else:

                self._log_to_syslog(journal_msg)



    def _log_invocation(self):

        

                                                                                 

                                                           

        log_args = dict()



        for param in self.params:

            canon = self.aliases.get(param, param)

            arg_opts = self.argument_spec.get(canon, {})

            no_log = arg_opts.get('no_log', None)



                                                                   

            if no_log is None and PASSWORD_MATCH.search(param):

                log_args[param] = 'NOT_LOGGING_PASSWORD'

                self.warn('Module did not set no_log for %s' % param)

            elif self.boolean(no_log):

                log_args[param] = 'NOT_LOGGING_PARAMETER'

            else:

                param_val = self.params[param]

                if not isinstance(param_val, (str, bytes)):

                    param_val = str(param_val)

                elif isinstance(param_val, str):

                    param_val = param_val.encode('utf-8')

                log_args[param] = heuristic_log_sanitize(param_val, self.no_log_values)



        msg = ['%s=%s' % (to_native(arg), to_native(val)) for arg, val in log_args.items()]

        if msg:

            msg = 'Invoked with %s' % ' '.join(msg)

        else:

            msg = 'Invoked'



        self.log(msg, log_args=log_args)



    def _set_cwd(self):

        try:

            cwd = os.getcwd()

            if not os.access(cwd, os.F_OK | os.R_OK):

                raise Exception()

            return cwd

        except Exception:

                                                                        

                                                                  

            for cwd in [self.tmpdir, os.path.expandvars('$HOME'), tempfile.gettempdir()]:

                try:

                    if os.access(cwd, os.F_OK | os.R_OK):

                        os.chdir(cwd)

                        return cwd

                except Exception:

                    pass

                                                            

                                                          

        return None



    def get_bin_path(self, arg, required=False, opt_dirs=None):

        



        bin_path = None

        try:

            bin_path = get_bin_path(arg=arg, opt_dirs=opt_dirs)

        except ValueError as e:

            if required:

                self.fail_json(msg=to_text(e))



        return bin_path



    def boolean(self, arg):

        

        if arg is None:

            return arg



        try:

            return boolean(arg)

        except TypeError as e:

            self.fail_json(msg=to_native(e))



    def jsonify(self, data):

                                                                                         

                    

                                                                      

                             

                                                                     

           



        try:

            return json.dumps(data, cls=_common_json._get_legacy_encoder())

        except UnicodeError as e:

            self.fail_json(msg=to_text(e))



    def from_json(self, data):

        return json.loads(data)



    def add_cleanup_file(self, path):

        if path not in self.cleanup_files:

            self.cleanup_files.append(path)



    def do_cleanup_files(self):

        for path in self.cleanup_files:

            self.cleanup(path)



    def _return_formatted(self, kwargs):

        _skip_stackwalk = True



        self.add_path_info(kwargs)



        if 'invocation' not in kwargs:

            kwargs['invocation'] = {'module_args': self.params}



        if 'warnings' in kwargs:

            self.deprecate(                                                                  

                msg='Passing `warnings` to `exit_json` or `fail_json` is deprecated.',

                version='2.23',

                help_text='Use `AnsibleModule.warn` instead.',

                deprecator=_deprecator.ANSIBLE_CORE_DEPRECATOR,

            )



            if isinstance(kwargs['warnings'], list):

                for w in kwargs['warnings']:

                    self.warn(w)

            else:

                self.warn(kwargs['warnings'])



        warnings = get_warnings()

        if warnings:

            kwargs['warnings'] = warnings



        if 'deprecations' in kwargs:

            self.deprecate(                                                                  

                msg='Passing `deprecations` to `exit_json` or `fail_json` is deprecated.',

                version='2.23',

                help_text='Use `AnsibleModule.deprecate` instead.',

                deprecator=_deprecator.ANSIBLE_CORE_DEPRECATOR,

            )



            if isinstance(kwargs['deprecations'], list):

                for d in kwargs['deprecations']:

                    if isinstance(d, (KeysView, Sequence)) and len(d) == 2:

                        self.deprecate(                                                                                                     

                            msg=d[0],

                            version=d[1],

                            deprecator=_deprecator.get_best_deprecator(),

                        )

                    elif isinstance(d, Mapping):

                        self.deprecate(                                                                                                        

                            msg=d['msg'],

                            version=d.get('version'),

                            date=d.get('date'),

                            deprecator=_deprecator.get_best_deprecator(collection_name=d.get('collection_name')),

                        )

                    else:

                        self.deprecate(                                                                                                

                            msg=d,

                            deprecator=_deprecator.get_best_deprecator(),

                        )

            else:

                self.deprecate(                                                                                                

                    msg=kwargs['deprecations'],

                    deprecator=_deprecator.get_best_deprecator(),

                )



        deprecations = get_deprecations()

        if deprecations:

            kwargs['deprecations'] = deprecations



                                         

        preserved = {k: v for k, v in kwargs.items() if v is None or isinstance(v, bool)}



                                 

        kwargs = remove_values(kwargs, self.no_log_values)



                                        

        kwargs.update(preserved)



        self._record_module_result(kwargs)



    def _record_module_result(self, o: dict[str, t.Any]) -> None:

        

        encoder = _json.get_module_encoder(_ANSIBLE_PROFILE, _json.Direction.MODULE_TO_CONTROLLER)

        print('\n%s' % json.dumps(o, cls=encoder))



    def exit_json(self, **kwargs) -> t.NoReturn:

        

        _skip_stackwalk = True



        self.do_cleanup_files()

        self._return_formatted(kwargs)

        sys.exit(0)



    def fail_json(self, msg: str, *, exception: BaseException | str | None = _UNSET, **kwargs) -> t.NoReturn:

        

        _skip_stackwalk = True



        msg = str(msg)                                                                    



        kwargs.update(

            failed=True,

            msg=msg,

        )



        if isinstance(exception, BaseException):

                                                        

                                                                                                                           



            kwargs.update(

                exception=_messages.ErrorSummary(

                    event=_messages.Event(

                        msg=msg,

                        formatted_traceback=_traceback.maybe_capture_traceback(msg, _traceback.TracebackEvent.ERROR),

                        chain=_messages.EventChain(

                            msg_reason=_errors.MSG_REASON_DIRECT_CAUSE,

                            traceback_reason="The above exception was the direct cause of the following error:",

                            event=_errors.EventFactory.from_exception(exception, _traceback.is_traceback_enabled(_traceback.TracebackEvent.ERROR)),

                        ),

                    ),

                ),

            )

        elif _traceback.is_traceback_enabled(_traceback.TracebackEvent.ERROR):

                                                                      

                                                                                                



            formatted_traceback: str | None



            if isinstance(exception, str):

                formatted_traceback = exception

            elif exception is _UNSET and (current_exception := t.cast(t.Optional[BaseException], sys.exc_info()[1])):

                formatted_traceback = _traceback.maybe_extract_traceback(current_exception, _traceback.TracebackEvent.ERROR)

            else:

                formatted_traceback = _traceback.maybe_capture_traceback(msg, _traceback.TracebackEvent.ERROR)



            if formatted_traceback:

                kwargs.update(exception=formatted_traceback)



        self.do_cleanup_files()

        self._return_formatted(kwargs)



        sys.exit(1)



    def fail_on_missing_params(self, required_params=None):

        if not required_params:

            return

        try:

            check_missing_parameters(self.params, required_params)

        except TypeError as e:

            self.fail_json(msg=to_native(e))



    def digest_from_file(self, filename, algorithm):

        

        b_filename = to_bytes(filename, errors='surrogate_or_strict')



        if not os.path.exists(b_filename):

            return None

        if os.path.isdir(b_filename):

            self.fail_json(msg="attempted to take checksum of directory: %s" % filename)



                                                                                      

        if hasattr(algorithm, 'hexdigest'):

            digest_method = algorithm

        else:

            try:

                digest_method = AVAILABLE_HASH_ALGORITHMS[algorithm]()

            except KeyError:

                self.fail_json(msg="Could not hash file '%s' with algorithm '%s'. Available algorithms: %s" %

                                   (filename, algorithm, ', '.join(AVAILABLE_HASH_ALGORITHMS)))



        blocksize = 64 * 1024

        infile = open(os.path.realpath(b_filename), 'rb')

        block = infile.read(blocksize)

        while block:

            digest_method.update(block)

            block = infile.read(blocksize)

        infile.close()

        return digest_method.hexdigest()



    def md5(self, filename):

        

        if 'md5' not in AVAILABLE_HASH_ALGORITHMS:

            raise ValueError('MD5 not available.  Possibly running in FIPS mode')

        return self.digest_from_file(filename, 'md5')



    def sha1(self, filename):

        

        return self.digest_from_file(filename, 'sha1')



    def sha256(self, filename):

        

        return self.digest_from_file(filename, 'sha256')



    def backup_local(self, fn):

        



        backupdest = ''

        if os.path.exists(fn):

                                                             

            ext = time.strftime("%Y-%m-%d@%H:%M:%S~", time.localtime(time.time()))

            backupdest = '%s.%s.%s' % (fn, os.getpid(), ext)



            if not self.check_mode:

                try:

                    self.preserved_copy(fn, backupdest)

                except (shutil.Error, IOError) as ex:

                    raise Exception(f'Could not make backup of {fn!r} to {backupdest!r}.') from ex



        return backupdest



    def cleanup(self, tmpfile):

        if os.path.exists(tmpfile):

            try:

                os.unlink(tmpfile)

            except OSError as e:

                sys.stderr.write("could not cleanup %s: %s" % (tmpfile, to_native(e)))



    def preserved_copy(self, src, dest):

        



                                

                                                                               

                                                                              

                                      



                                   

                                                                               

                                                                              

                                                                    



        shutil.copy2(src, dest)



                         

        if self.selinux_enabled():

            context = self.selinux_context(src)

            self.set_context_if_different(dest, context, False)



                  

        try:

            dest_stat = os.stat(src)

            tmp_stat = os.stat(dest)

            if dest_stat and (tmp_stat.st_uid != dest_stat.st_uid or tmp_stat.st_gid != dest_stat.st_gid):

                os.chown(dest, dest_stat.st_uid, dest_stat.st_gid)

        except OSError as e:

            if e.errno != errno.EPERM:

                raise



                            

        current_attribs = self.get_file_attributes(src, include_version=False)

        current_attribs = current_attribs.get('attr_flags', '')

        self.set_attributes_if_different(dest, current_attribs, True)



    def atomic_move(self, src, dest, unsafe_writes=False, keep_dest_attrs=True):

        

        context = None

        dest_stat = None

        b_src = to_bytes(src, errors='surrogate_or_strict')

        b_dest = to_bytes(dest, errors='surrogate_or_strict')

        if os.path.exists(b_dest) and keep_dest_attrs:

            try:

                dest_stat = os.stat(b_dest)

                os.chown(b_src, dest_stat.st_uid, dest_stat.st_gid)

                shutil.copystat(b_dest, b_src)

                os.utime(b_src, times=(time.time(), time.time()))

            except OSError as e:

                if e.errno != errno.EPERM:

                    raise

            if self.selinux_enabled():

                context = self.selinux_context(dest)

        else:

            if self.selinux_enabled():

                context = self.selinux_default_context(dest)



        creating = not os.path.exists(b_dest)



        try:

                                                                                                                               

            os.rename(b_src, b_dest)

        except OSError as ex:

            if ex.errno in (errno.EPERM, errno.EXDEV, errno.EACCES, errno.ETXTBSY, errno.EBUSY):

                                                                                                              

                                                                                                                           

                                                                       

                                                                              

                                                                   

                b_dest_dir = os.path.dirname(b_dest)

                b_suffix = os.path.basename(b_dest)

                tmp_dest_name = None

                try:

                    tmp_dest_fd, tmp_dest_name = tempfile.mkstemp(prefix=b'.ansible_tmp', dir=b_dest_dir, suffix=b_suffix)

                except OSError as ex:

                    if unsafe_writes:

                        self._unsafe_writes(b_src, b_dest)

                    else:

                        raise Exception(

                            f'The destination directory {os.path.dirname(dest)!r} is not writable by the current user.'

                        ) from ex



                if tmp_dest_name:

                    b_tmp_dest_name = to_bytes(tmp_dest_name, errors='surrogate_or_strict')



                    try:

                        try:

                                                                                                                                                   

                            os.close(tmp_dest_fd)

                                                                           

                            try:

                                shutil.move(b_src, b_tmp_dest_name, copy_function=shutil.copy if keep_dest_attrs else shutil.copy2)

                            except OSError:

                                                                       

                                                                   

                                if keep_dest_attrs:

                                    shutil.copy(b_src, b_tmp_dest_name)

                                else:

                                    shutil.copy2(b_src, b_tmp_dest_name)



                            if self.selinux_enabled():

                                self.set_context_if_different(

                                    b_tmp_dest_name, context, False)

                            try:

                                tmp_stat = os.stat(b_tmp_dest_name)

                                if keep_dest_attrs:

                                    if dest_stat and (tmp_stat.st_uid != dest_stat.st_uid or tmp_stat.st_gid != dest_stat.st_gid):

                                        os.chown(b_tmp_dest_name, dest_stat.st_uid, dest_stat.st_gid)

                                    os.utime(b_tmp_dest_name, times=(time.time(), time.time()))

                            except OSError as ex:

                                if ex.errno != errno.EPERM:

                                    raise

                            try:

                                os.rename(b_tmp_dest_name, b_dest)

                            except (shutil.Error, OSError) as ex:

                                if unsafe_writes and ex.errno == errno.EBUSY:

                                    self._unsafe_writes(b_tmp_dest_name, b_dest)

                                else:

                                    raise Exception(

                                        f'Unable to make {src!r} into to {dest!r}, failed final rename from {to_text(b_tmp_dest_name)!r}.'

                                    ) from ex

                        except (shutil.Error, OSError) as ex:

                            if unsafe_writes:

                                self._unsafe_writes(b_src, b_dest)

                            else:

                                raise Exception(f'Failed to replace {dest!r} with {src!r}.') from ex

                    finally:

                        self.cleanup(b_tmp_dest_name)

            else:

                raise Exception(f'Could not replace {dest!r} with {src!r}.') from ex



        if creating:

                                                            

                                                 

            umask = os.umask(0)

            os.umask(umask)

            os.chmod(b_dest, S_IRWU_RWG_RWO & ~umask)

            dest_dir_stat = os.stat(os.path.dirname(b_dest))

            try:

                if dest_dir_stat.st_mode & stat.S_ISGID:

                    os.chown(b_dest, os.geteuid(), dest_dir_stat.st_gid)

                else:

                    os.chown(b_dest, os.geteuid(), os.getegid())

            except OSError:

                                                                           

                                                                   

                pass



        if self.selinux_enabled():

                                               

            self.set_context_if_different(dest, context, False)



    def _unsafe_writes(self, src, dest):

                                                                                       

                                                                                       

        try:

            with open(dest, 'wb') as out_dest:

                with open(src, 'rb') as in_src:

                    shutil.copyfileobj(in_src, out_dest)

        except (shutil.Error, OSError) as ex:

            raise Exception(f'Could not write data to file {dest!r} from {src!r}.') from ex



    def _clean_args(self, args):



        if not self._clean:

                                                                                   

                                                                       

            to_clean_args = args

            if isinstance(args, bytes):

                to_clean_args = to_text(args)

            if isinstance(args, (str, bytes)):

                to_clean_args = shlex.split(to_clean_args)



            clean_args = []

            is_passwd = False

            for arg in (to_native(a) for a in to_clean_args):

                if is_passwd:

                    is_passwd = False

                    clean_args.append('********')

                    continue

                if PASSWD_ARG_RE.match(arg):

                    sep_idx = arg.find('=')

                    if sep_idx > -1:

                        clean_args.append('%s=********' % arg[:sep_idx])

                        continue

                    else:

                        is_passwd = True

                arg = heuristic_log_sanitize(arg, self.no_log_values)

                clean_args.append(arg)

            self._clean = ' '.join(shlex.quote(arg) for arg in clean_args)



        return self._clean



    def run_command(self, args, check_rc=False, close_fds=True, executable=None, data=None, binary_data=False, path_prefix=None, cwd=None,

                    use_unsafe_shell=False, prompt_regex=None, environ_update=None, umask=None, encoding='utf-8', errors='surrogate_or_strict',

                    expand_user_and_vars=True, pass_fds=None, before_communicate_callback=None, ignore_invalid_cwd=True, handle_exceptions=True):

        

                                     

        self._clean = None



        if not isinstance(args, (list, bytes, str)):

            msg = "Argument 'args' to run_command must be list or string"

            self.fail_json(rc=257, cmd=args, msg=msg)



        shell = False

        if use_unsafe_shell:



                                                          

            if isinstance(args, list):

                args = b" ".join([to_bytes(shlex.quote(x), errors='surrogate_or_strict') for x in args])

            else:

                args = to_bytes(args, errors='surrogate_or_strict')



                                                            

            if executable:

                executable = to_bytes(executable, errors='surrogate_or_strict')

                args = [executable, b'-c', args]

            elif self._shell not in (None, '/bin/sh'):

                args = [to_bytes(self._shell, errors='surrogate_or_strict'), b'-c', args]

            else:

                shell = True

        else:

                                    

            if isinstance(args, (bytes, str)):

                args = shlex.split(to_text(args, errors='surrogateescape'))



                                                             

            if expand_user_and_vars:

                args = [to_bytes(os.path.expanduser(os.path.expandvars(x)), errors='surrogate_or_strict') for x in args if x is not None]

            else:

                args = [to_bytes(x, errors='surrogate_or_strict') for x in args if x is not None]



        prompt_re = None

        if prompt_regex:

            if isinstance(prompt_regex, str):

                prompt_regex = to_bytes(prompt_regex, errors='surrogateescape')

            try:

                prompt_re = re.compile(prompt_regex, re.MULTILINE)

            except re.error:

                self.fail_json(msg="invalid prompt regular expression given to run_command")



        rc = 0

        msg = None

        st_in = None



        env = os.environ.copy()

                                                             

        env.update(self.run_command_environ_update or {})

        env.update(environ_update or {})

        if path_prefix:

            path = env.get('PATH', '')

            if path:

                env['PATH'] = "%s:%s" % (path_prefix, path)

            else:

                env['PATH'] = path_prefix



                                                                                 

                                                                            

                                                                    

                                                                                



                                                 

        if 'PYTHONPATH' in env:

            pypaths = [x for x in env['PYTHONPATH'].split(':')

                       if x and

                       not x.endswith('/ansible_modlib.zip') and

                       not x.endswith('/debug_dir')]

            if pypaths and any(pypaths):

                env['PYTHONPATH'] = ':'.join(pypaths)



        if data:

            st_in = subprocess.PIPE



        def preexec():

            if umask:

                os.umask(umask)



        kwargs = dict(

            executable=executable,

            shell=shell,

            close_fds=close_fds,

            stdin=st_in,

            stdout=subprocess.PIPE,

            stderr=subprocess.PIPE,

            preexec_fn=preexec,

            env=env,

        )

        if pass_fds:

            kwargs["pass_fds"] = pass_fds



                                                        

        if cwd:

            cwd = to_bytes(os.path.abspath(os.path.expanduser(cwd)), errors='surrogate_or_strict')

            if os.path.isdir(cwd):

                kwargs['cwd'] = cwd

            elif not ignore_invalid_cwd:

                self.fail_json(msg="Provided cwd is not a valid directory: %s" % cwd)



        try:

            if self._debug:

                self.log('Executing: ' + self._clean_args(args))

            cmd = subprocess.Popen(args, **kwargs)

            if before_communicate_callback:

                before_communicate_callback(cmd)



            stdout = b''

            stderr = b''



                                                                                         

                                                                            

                                                                                 

                       

            if hasattr(selectors, 'PollSelector'):

                selector = selectors.PollSelector()

            else:

                selector = selectors.SelectSelector()



            if data:

                if not binary_data:

                    data += '\n'

                if isinstance(data, str):

                    data = to_bytes(data)



            selector.register(cmd.stdout, selectors.EVENT_READ)

            selector.register(cmd.stderr, selectors.EVENT_READ)



            if os.name == 'posix':

                fcntl.fcntl(cmd.stdout.fileno(), fcntl.F_SETFL, fcntl.fcntl(cmd.stdout.fileno(), fcntl.F_GETFL) | os.O_NONBLOCK)

                fcntl.fcntl(cmd.stderr.fileno(), fcntl.F_SETFL, fcntl.fcntl(cmd.stderr.fileno(), fcntl.F_GETFL) | os.O_NONBLOCK)



            if data:

                cmd.stdin.write(data)

                cmd.stdin.close()



            while True:

                                                                          

                                                                          

                                                                         

                                                                           

                events = selector.select(1)

                stdout_changed = False

                for key, event in events:

                    b_chunk = key.fileobj.read(32768)

                    if not b_chunk:

                        selector.unregister(key.fileobj)

                    elif key.fileobj == cmd.stdout:

                        stdout += b_chunk

                        stdout_changed = True

                    elif key.fileobj == cmd.stderr:

                        stderr += b_chunk



                                                                              

                                                      

                if prompt_re and stdout_changed and prompt_re.search(stdout) and not data:

                    if encoding:

                        stdout = to_native(stdout, encoding=encoding, errors=errors)

                    return (257, stdout, "A prompt was encountered while running a command, but no input data was specified")



                                                                                         

                                               

                if (not events or not selector.get_map()) and cmd.poll() is not None:

                    break



                                                                             

                                                                             

                                                                                        

                elif not selector.get_map() and cmd.poll() is None:

                    cmd.wait()

                                                                                

                                                                    

                    break



            cmd.stdout.close()

            cmd.stderr.close()

            selector.close()



            rc = cmd.returncode

        except OSError as ex:

            if handle_exceptions:

                self.fail_json(rc=ex.errno, stdout='', stderr='', msg="Error executing command.", cmd=self._clean_args(args), exception=ex)

            else:

                raise

        except Exception as ex:

            if handle_exceptions:

                self.fail_json(rc=257, stdout='', stderr='', msg="Error executing command.", cmd=self._clean_args(args), exception=ex)

            else:

                raise



        if rc != 0 and check_rc:

            msg = heuristic_log_sanitize(stderr.rstrip(), self.no_log_values)

            self.fail_json(cmd=self._clean_args(args), rc=rc, stdout=stdout, stderr=stderr, msg=msg)



        if encoding is not None:

            return (rc, to_native(stdout, encoding=encoding, errors=errors),

                    to_native(stderr, encoding=encoding, errors=errors))



        return (rc, stdout, stderr)



    def append_to_file(self, filename, str):

        filename = os.path.expandvars(os.path.expanduser(filename))

        with open(filename, 'a') as fh:

            fh.write(str)



    def bytes_to_human(self, size):

        return bytes_to_human(size)



                                 

    pretty_bytes = bytes_to_human



    def human_to_bytes(self, number, isbits=False):

        return human_to_bytes(number, isbits)



     

                      

     



                                                          

    is_executable = is_executable



    @staticmethod

    def get_buffer_size(fd):

        try:

                                   

            buffer_size = fcntl.fcntl(fd, 1032)

        except Exception:

            try:

                                                                                                                 

                buffer_size = select.PIPE_BUF

            except Exception:

                buffer_size = 9000                           



        return buffer_size





def get_module_path():

    return os.path.dirname(os.path.realpath(__file__))





_mini_six = {

    "b": lambda s: s.encode("latin-1"),

    "PY2": False,

    "PY3": True,

    "text_type": str,

    "binary_type": bytes,

    "string_types": (str,),

    "integer_types": (int,),

    "iteritems": lambda d, **kw: iter(d.items(**kw)),

}





def __getattr__(importable_name):

    

    if importable_name == 'datetime':

        import datetime

        importable = datetime

    elif importable_name == 'signal':

        import signal

        importable = signal

    elif importable_name == 'types':

        import types

        importable = types

    elif importable_name == 'chain':

        from itertools import chain

        importable = chain

    elif importable_name == 'repeat':

        from itertools import repeat

        importable = repeat

    elif importable_name == 'map':

        importable = map

    elif importable_name == 'shlex_quote':

        importable = shlex.quote

    elif (importable := _mini_six.get(importable_name, ...)) is ...:

        raise AttributeError(f"module {__name__!r} has no attribute {importable_name!r}")



    deprecate(

        msg=f"Importing '{importable_name}' from '{__name__}' is deprecated.",

        version="2.21",

    )

    return importable

