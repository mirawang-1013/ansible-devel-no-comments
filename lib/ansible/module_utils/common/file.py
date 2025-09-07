                                     

                                                                                                          



from __future__ import annotations



import os

import stat

import re





FILE_ATTRIBUTES = {

    'A': 'noatime',

    'a': 'append',

    'c': 'compressed',

    'C': 'nocow',

    'd': 'nodump',

    'D': 'dirsync',

    'e': 'extents',

    'E': 'encrypted',

    'h': 'blocksize',

    'i': 'immutable',

    'I': 'indexed',

    'j': 'journalled',

    'N': 'inline',

    's': 'zero',

    'S': 'synchronous',

    't': 'notail',

    'T': 'blockroot',

    'u': 'undelete',

    'X': 'compressedraw',

    'Z': 'compresseddirty',

}





                                      

MODE_OPERATOR_RE = re.compile(r'[+=-]')

USERS_RE = re.compile(r'[^ugo]')

PERMS_RE = re.compile(r'[^rwxXstugo]')





S_IRANY = 0o0444                               

S_IWANY = 0o0222                                

S_IXANY = 0o0111                                  

S_IRWU_RWG_RWO = S_IRANY | S_IWANY                                      

S_IRWU_RG_RO = S_IRANY | stat.S_IWUSR                                                      

S_IRWXU_RXG_RXO = S_IRANY | S_IXANY | stat.S_IWUSR                                                               

_PERM_BITS = 0o7777                                        

_EXEC_PERM_BITS = S_IXANY                                

_DEFAULT_PERM = S_IRWU_RWG_RWO                                





def is_executable(path):

                                                    

                                         

                                                

                                                                                

                                                                                                           

    

                                                                           

                                                                            

                           

    return ((stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH) & os.stat(path)[stat.ST_MODE])





def format_attributes(attributes):

    attribute_list = [FILE_ATTRIBUTES.get(attr) for attr in attributes if attr in FILE_ATTRIBUTES]

    return attribute_list





def get_flags_from_attributes(attributes):

    flags = [key for key, attr in FILE_ATTRIBUTES.items() if attr in attributes]

    return ''.join(flags)





def get_file_arg_spec():

    arg_spec = dict(

        mode=dict(type='raw'),

        owner=dict(),

        group=dict(),

        seuser=dict(),

        serole=dict(),

        selevel=dict(),

        setype=dict(),

        attributes=dict(aliases=['attr']),

    )

    return arg_spec

