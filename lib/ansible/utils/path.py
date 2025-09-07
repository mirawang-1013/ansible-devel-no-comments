                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



import os

import shutil



from ansible.errors import AnsibleError

from ansible.module_utils.common.text.converters import to_bytes, to_text





__all__ = ['unfrackpath', 'makedirs_safe']





def unfrackpath(path, follow=True, basedir=None):

    



    b_basedir = to_bytes(basedir, errors='surrogate_or_strict', nonstring='passthru')



    if b_basedir is None:

        b_basedir = to_bytes(os.getcwd(), errors='surrogate_or_strict')

    elif os.path.isfile(b_basedir):

        b_basedir = os.path.dirname(b_basedir)



    b_final_path = os.path.expanduser(os.path.expandvars(to_bytes(path, errors='surrogate_or_strict')))



    if not os.path.isabs(b_final_path):

        b_final_path = os.path.join(b_basedir, b_final_path)



    if follow:

        b_final_path = os.path.realpath(b_final_path)



    return to_text(os.path.normpath(b_final_path), errors='surrogate_or_strict')





def makedirs_safe(path, mode=None):

    



    rpath = unfrackpath(path)

    b_rpath = to_bytes(rpath)

    if not os.path.exists(b_rpath):

        try:

            if mode:

                os.makedirs(b_rpath, mode, exist_ok=True)

            else:

                os.makedirs(b_rpath, exist_ok=True)

        except OSError as ex:

            raise AnsibleError(f"Unable to create local directories {rpath!r}.") from ex





def basedir(source):

    

    source = to_bytes(source, errors='surrogate_or_strict')

    dname = None

    if os.path.isdir(source):

        dname = source

    elif source in [None, '', '.']:

        dname = os.getcwd()

    elif os.path.isfile(source):

        dname = os.path.dirname(source)



    if dname:

                                                                 

        dname = os.path.abspath(dname)



    return to_text(dname, errors='surrogate_or_strict')





def cleanup_tmp_file(path, warn=False):

    

    try:

        if os.path.exists(path):

            try:

                if os.path.isdir(path):

                    shutil.rmtree(path)

                elif os.path.isfile(path):

                    os.unlink(path)

            except Exception as e:

                if warn:

                                                             

                    from ansible.utils.display import Display

                    display = Display()

                    display.display(u'Unable to remove temporary file {0}'.format(to_text(e)))

    except Exception:

        pass





def is_subpath(child, parent, real=False):

    

    test = False



    abs_child = unfrackpath(child, follow=False)

    abs_parent = unfrackpath(parent, follow=False)



    if real:

        abs_child = os.path.realpath(abs_child)

        abs_parent = os.path.realpath(abs_parent)



    c = abs_child.split(os.path.sep)

    p = abs_parent.split(os.path.sep)



    try:

        test = c[:len(p)] == p

    except IndexError:

                                                           

        pass



    return test

