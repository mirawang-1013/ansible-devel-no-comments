                                                          

                                                  

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import json

import os

import os.path

import stat

import tempfile



from ansible import constants as C

from ansible.errors import AnsibleError, AnsibleActionFail, AnsibleFileNotFound

from ansible.module_utils.basic import FILE_COMMON_ARGUMENTS

from ansible.module_utils.common.text.converters import to_bytes, to_text

from ansible.module_utils.parsing.convert_bool import boolean

from ansible.plugins.action import ActionBase

from ansible.utils.hashing import checksum





                                                                               

REAL_FILE_ARGS = frozenset(FILE_COMMON_ARGUMENTS.keys()).union(

                          ('state', 'path', '_original_basename', 'recurse', 'force',

                           '_diff_peek', 'src'))





def _create_remote_file_args(module_args):

    

    return dict((k, v) for k, v in module_args.items() if k in REAL_FILE_ARGS)





def _create_remote_copy_args(module_args):

    

    return dict((k, v) for k, v in module_args.items() if k not in ('content', 'decrypt'))





def _walk_dirs(topdir, base_path=None, local_follow=False, trailing_slash_detector=None):

    

                                                 



    r_files = {'files': [], 'directories': [], 'symlinks': []}



    def _recurse(topdir, rel_offset, parent_dirs, rel_base=u''):

        

        for base_path, sub_folders, files in os.walk(topdir):

            for filename in files:

                filepath = os.path.join(base_path, filename)

                dest_filepath = os.path.join(rel_base, filepath[rel_offset:])



                if os.path.islink(filepath):

                                            

                    real_file = os.path.realpath(filepath)

                    if local_follow and os.path.isfile(real_file):

                                                                

                        r_files['files'].append((real_file, dest_filepath))

                    else:

                                                             

                        r_files['symlinks'].append((os.readlink(filepath), dest_filepath))

                else:

                                        

                    r_files['files'].append((filepath, dest_filepath))



            for dirname in sub_folders:

                dirpath = os.path.join(base_path, dirname)

                dest_dirpath = os.path.join(rel_base, dirpath[rel_offset:])

                real_dir = os.path.realpath(dirpath)

                dir_stats = os.stat(real_dir)



                if os.path.islink(dirpath):

                    if local_follow:

                        if (dir_stats.st_dev, dir_stats.st_ino) in parent_dirs:

                                                                             

                                                               

                            r_files['symlinks'].append((os.readlink(dirpath), dest_dirpath))

                        else:

                                                                              

                            new_parents = set()

                            parent_dir_list = os.path.dirname(dirpath).split(os.path.sep)

                            for parent in range(len(parent_dir_list), 0, -1):

                                parent_stat = os.stat(u'/'.join(parent_dir_list[:parent]))

                                if (parent_stat.st_dev, parent_stat.st_ino) in parent_dirs:

                                                                              

                                                                           

                                                                             

                                                         

                                    break

                                new_parents.add((parent_stat.st_dev, parent_stat.st_ino))



                            if (dir_stats.st_dev, dir_stats.st_ino) in new_parents:

                                                                            

                                           

                                r_files['symlinks'].append((os.readlink(dirpath), dest_dirpath))

                            else:

                                                                              

                                r_files['directories'].append((real_dir, dest_dirpath))

                                offset = len(real_dir) + 1

                                _recurse(real_dir, offset, parent_dirs.union(new_parents), rel_base=dest_dirpath)

                    else:

                                                            

                        r_files['symlinks'].append((os.readlink(dirpath), dest_dirpath))

                else:

                                             

                    r_files['directories'].append((dirpath, dest_dirpath))



                                                                         

                                         

    source_trailing_slash = False

    if trailing_slash_detector:

        source_trailing_slash = trailing_slash_detector(topdir)

    else:

        source_trailing_slash = topdir.endswith(os.path.sep)



                                                                         

           

    if base_path is None:

        base_path = topdir

    if not source_trailing_slash:

        base_path = os.path.dirname(base_path)

    if topdir.startswith(base_path):

        offset = len(base_path)



                                                   

    if trailing_slash_detector and not trailing_slash_detector(base_path):

        offset += 1

    elif not base_path.endswith(os.path.sep):

        offset += 1



    if os.path.islink(topdir) and not local_follow:

        r_files['symlinks'] = (os.readlink(topdir), os.path.basename(topdir))

        return r_files



    dir_stats = os.stat(topdir)

    parents = frozenset(((dir_stats.st_dev, dir_stats.st_ino),))

                                           

    _recurse(topdir, offset, parents)



    return r_files





class ActionModule(ActionBase):



    TRANSFERS_FILES = True



    def _ensure_invocation(self, result):

                                                                              

                                                                  

                                

                                                                                              

                                                                                            

        if 'invocation' not in result:

            if self._task.no_log:

                result['invocation'] = "CENSORED: no_log is set"

            else:

                                                                                 

                                                        

                result['invocation'] = self._task.args.copy()

                result['invocation']['module_args'] = self._task.args.copy()



        if isinstance(result['invocation'], dict):

            if 'content' in result['invocation']:

                result['invocation']['content'] = 'CENSORED: content is a no_log parameter'

            if result['invocation'].get('module_args', {}).get('content') is not None:

                result['invocation']['module_args']['content'] = 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER'



        return result



    def _copy_file(self, source_full, source_rel, content, content_tempfile,

                   dest, task_vars, follow):

        decrypt = boolean(self._task.args.get('decrypt', True), strict=False)

        force = boolean(self._task.args.get('force', 'yes'), strict=False)

        raw = boolean(self._task.args.get('raw', 'no'), strict=False)



        result = {}

        result['diff'] = []



                                                                                      

        try:

            source_full = self._loader.get_real_file(source_full, decrypt=decrypt)

        except AnsibleFileNotFound as e:

            result['failed'] = True

            result['msg'] = "could not find src=%s, %s" % (source_full, to_text(e))

            return result



                                                                

                                                                     

        lmode = None

        if self._task.args.get('mode', None) == 'preserve':

            lmode = '0%03o' % stat.S_IMODE(os.stat(source_full).st_mode)



                                                                       

                                                                        

                                                     

        if self._connection._shell.path_has_trailing_slash(dest):

            dest_file = self._connection._shell.join_path(dest, source_rel)

        else:

            dest_file = dest



                                         

        dest_status = self._execute_remote_stat(dest_file, all_vars=task_vars, follow=follow, checksum=force)



        if dest_status['exists'] and dest_status['isdir']:

                                      

            if content is not None:

                                                                                          

                self._remove_tempfile_if_content_defined(content, content_tempfile)

                result['failed'] = True

                result['msg'] = "can not use content with a dir as dest"

                return result

            else:

                                                                                                   

                dest_file = self._connection._shell.join_path(dest, source_rel)

                dest_status = self._execute_remote_stat(dest_file, all_vars=task_vars, follow=follow, checksum=force)



        if dest_status['exists'] and not force:

                                                               

            return None



                                            

        local_checksum = checksum(source_full)



        if local_checksum != dest_status['checksum']:

                                                                        



            if self._task.diff and not raw:

                result['diff'].append(self._get_diff_data(dest_file, source_full, task_vars, content))



            if self._task.check_mode:

                self._remove_tempfile_if_content_defined(content, content_tempfile)

                result['changed'] = True

                return result



                                                                      

            tmp_src = self._connection._shell.join_path(self._connection._shell.tmpdir, '.source')



                                                

            suffix = os.path.splitext(dest_file)[1]

            if suffix:

                tmp_src += suffix



            remote_path = None



            if not raw:

                remote_path = self._transfer_file(source_full, tmp_src)

            else:

                self._transfer_file(source_full, dest_file)



                                                                                         

            self._remove_tempfile_if_content_defined(content, content_tempfile)

            self._loader.cleanup_tmp_file(source_full)



                                                                                                 

                                                                                                 

                                                                                              

                                                                                       

                                                                            

            if remote_path:

                self._fixup_perms2((self._connection._shell.tmpdir, remote_path))



            if raw:

                                                               

                return None



                                 



                                                                     

                                                                                                 

            new_module_args = _create_remote_copy_args(self._task.args)

            new_module_args.update(

                dict(

                    src=tmp_src,

                    dest=dest,

                    _original_basename=source_rel,

                    follow=follow

                )

            )

            if not self._task.args.get('checksum'):

                new_module_args['checksum'] = local_checksum



            if lmode:

                new_module_args['mode'] = lmode



            module_return = self._execute_module(module_name='ansible.legacy.copy', module_args=new_module_args, task_vars=task_vars)



        else:

                                                                                        

                                                                  

            self._remove_tempfile_if_content_defined(content, content_tempfile)

            self._loader.cleanup_tmp_file(source_full)



            if raw:

                return None



                                                                                  

                                                                                         

                                                           

            if follow:

                dest_status_nofollow = self._execute_remote_stat(dest_file, all_vars=task_vars, follow=False)

                if dest_status_nofollow['islnk'] and 'lnk_source' in dest_status_nofollow.keys():

                    dest = dest_status_nofollow['lnk_source']



                                          

            new_module_args = _create_remote_file_args(self._task.args)

            new_module_args.update(

                dict(

                    dest=dest,

                    _original_basename=source_rel,

                    recurse=False,

                    state='file',

                )

            )

                                                                              

            try:

                del new_module_args['src']

            except KeyError:

                pass



            if lmode:

                new_module_args['mode'] = lmode



                                      

            module_return = self._execute_module(module_name='ansible.legacy.file', module_args=new_module_args, task_vars=task_vars)



        if not module_return.get('checksum'):

            module_return['checksum'] = local_checksum



        result.update(module_return)

        return result



    def _create_content_tempfile(self, content):

        

        fd, content_tempfile = tempfile.mkstemp(dir=C.DEFAULT_LOCAL_TMP, prefix='.')

        content = to_bytes(content)

        try:

            with os.fdopen(fd, 'wb') as f:

                f.write(content)

        except Exception as err:

            os.remove(content_tempfile)

            raise Exception(err)

        return content_tempfile



    def _remove_tempfile_if_content_defined(self, content, content_tempfile):

        if content is not None:

            os.remove(content_tempfile)



    def run(self, tmp=None, task_vars=None):

        

        if task_vars is None:

            task_vars = dict()



        result = super(ActionModule, self).run(tmp, task_vars)



        del tmp                                



                                                        

        for internal in ('_original_basename', '_diff_peek'):

            if self._task.args.get(internal, None) is not None:

                raise AnsibleActionFail(f'Invalid parameter specified: "{internal}"')



        source = self._task.args.get('src', None)

        content = self._task.args.get('content', None)

        dest = self._task.args.get('dest', None)

        remote_src = boolean(self._task.args.get('remote_src', False), strict=False)

        local_follow = boolean(self._task.args.get('local_follow', True), strict=False)



        result['failed'] = True

        if not source and content is None:

            result['msg'] = 'src (or content) is required'

        elif not dest:

            result['msg'] = 'dest is required'

        elif source and content is not None:

            result['msg'] = 'src and content are mutually exclusive'

        elif content is not None and dest is not None and dest.endswith("/"):

            result['msg'] = "can not use content with a dir as dest"

        else:

            del result['failed']



        if result.get('failed'):

            return self._ensure_invocation(result)



                                                                                    

        content_tempfile = None



                                                                              

        if content is not None:

            try:

                                                                             

                                                                          

                if isinstance(content, dict) or isinstance(content, list):

                    content_tempfile = self._create_content_tempfile(json.dumps(content))

                else:

                    content_tempfile = self._create_content_tempfile(content)

                source = content_tempfile

            except Exception as ex:

                self._ensure_invocation(result)



                raise AnsibleActionFail(message="could not write content temp file", result=result) from ex



                                                     

                                                                

        elif remote_src:

            result.update(self._execute_module(module_name='ansible.legacy.copy', task_vars=task_vars))

            return self._ensure_invocation(result)

        else:

                                                                              

                                                                          

                                                                            

                                                    

            trailing_slash = source.endswith(os.path.sep)

            try:

                                        

                source = self._find_needle('files', source)

            except AnsibleError as ex:

                self._ensure_invocation(result)



                raise AnsibleActionFail(result=result) from ex



            if trailing_slash != source.endswith(os.path.sep):

                if source[-1] == os.path.sep:

                    source = source[:-1]

                else:

                    source = source + os.path.sep



                                                                                                           

        source_files = {'files': [], 'directories': [], 'symlinks': []}



                                                                                                       

        if os.path.isdir(to_bytes(source, errors='surrogate_or_strict')):

                                                                             

            source_files = _walk_dirs(source, local_follow=local_follow,

                                      trailing_slash_detector=self._connection._shell.path_has_trailing_slash)



                                                                  

                                                                        

            if not self._connection._shell.path_has_trailing_slash(dest):

                dest = self._connection._shell.join_path(dest, '')

                                                                          

                                                                            

                                                  

        else:

            source_files['files'] = [(source, os.path.basename(source))]



        changed = False

        module_return = dict(changed=False)



                                                 

                                                               

        module_executed = False



                                            

        dest = self._remote_expand_user(dest)



        implicit_directories = set()

        for source_full, source_rel in source_files['files']:

                                                                           

                                                    



                                                                         

            if source_files['directories']:

                follow = False

            else:

                follow = boolean(self._task.args.get('follow', False), strict=False)



            module_return = self._copy_file(source_full, source_rel, content, content_tempfile, dest, task_vars, follow)

            if module_return is None:

                continue



            if module_return.get('failed'):

                result.update(module_return)

                return self._ensure_invocation(result)



            paths = os.path.split(source_rel)

            dir_path = ''

            for dir_component in paths:

                os.path.join(dir_path, dir_component)

                implicit_directories.add(dir_path)

            if 'diff' in result and not result['diff']:

                del result['diff']

            module_executed = True

            changed = changed or module_return.get('changed', False)



        for src, dest_path in source_files['directories']:

                                                                          

                          

            if dest_path in implicit_directories:

                continue



                                             

            new_module_args = _create_remote_file_args(self._task.args)

            new_module_args['path'] = os.path.join(dest, dest_path)

            new_module_args['state'] = 'directory'

            new_module_args['mode'] = self._task.args.get('directory_mode', None)

            new_module_args['recurse'] = False

            del new_module_args['src']



            module_return = self._execute_module(module_name='ansible.legacy.file', module_args=new_module_args, task_vars=task_vars)



            if module_return.get('failed'):

                result.update(module_return)

                return self._ensure_invocation(result)



            module_executed = True

            changed = changed or module_return.get('changed', False)



        for target_path, dest_path in source_files['symlinks']:

                                

            new_module_args = _create_remote_file_args(self._task.args)

            new_module_args['path'] = os.path.join(dest, dest_path)

            new_module_args['src'] = target_path

            new_module_args['state'] = 'link'

            new_module_args['force'] = True



                                                                   

            if source_files['directories']:

                new_module_args['follow'] = False



                                                                             

                                                         

            if new_module_args.get('mode', None) == 'preserve':

                new_module_args.pop('mode')



            module_return = self._execute_module(module_name='ansible.legacy.file', module_args=new_module_args, task_vars=task_vars)

            module_executed = True



            if module_return.get('failed'):

                result.update(module_return)

                return self._ensure_invocation(result)



            changed = changed or module_return.get('changed', False)



        if module_executed and len(source_files['files']) == 1:

            result.update(module_return)



                                                                  

                                                                      

            if 'path' in result and 'dest' not in result:

                result['dest'] = result['path']

        else:

            result.update(dict(dest=dest, src=source, changed=changed))



                         

        self._remove_tmp_path(self._connection._shell.tmpdir)



        return self._ensure_invocation(result)

