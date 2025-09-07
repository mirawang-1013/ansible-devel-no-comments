                                     

                                                                                                          



from __future__ import annotations



import os



from ansible.module_utils.common.file import is_executable

from ansible.module_utils.common.warnings import deprecate





def get_bin_path(arg, opt_dirs=None, required=None):

    

    if required is not None:

        deprecate(

            msg="The `required` parameter in `get_bin_path` API is deprecated.",

            version="2.21",

        )



    paths = []

    sbin_paths = ['/sbin', '/usr/sbin', '/usr/local/sbin']

    opt_dirs = [] if opt_dirs is None else opt_dirs



                                              

                     

    for d in opt_dirs:

        if d is not None and os.path.exists(d):

            paths.append(d)

                             

    paths += os.environ.get('PATH', '').split(os.pathsep)



                                               

    for p in sbin_paths:

        if p not in paths and os.path.exists(p):

            paths.append(p)



                       

    bin_path = None

    for d in paths:

        if not d:

            continue

        path = os.path.join(d, arg)

        if os.path.exists(path) and not os.path.isdir(path) and is_executable(path):

                             

            bin_path = path

            break



    if bin_path is None:

        raise ValueError('Failed to find required executable "%s" in paths: %s' % (arg, os.pathsep.join(paths)))



    return bin_path

