                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import os



from hashlib import sha1



try:

    from hashlib import md5 as _md5

except ImportError:

                                            

    _md5 = None



from ansible.errors import AnsibleError

from ansible.module_utils.common.text.converters import to_bytes





def secure_hash_s(data, hash_func=sha1):

    



    digest = hash_func()

    data = to_bytes(data, errors='surrogate_or_strict')

    digest.update(data)

    return digest.hexdigest()





def secure_hash(filename, hash_func=sha1):

    



    if not os.path.exists(to_bytes(filename, errors='surrogate_or_strict')) or os.path.isdir(to_bytes(filename, errors='strict')):

        return None

    digest = hash_func()

    blocksize = 64 * 1024

    try:

        with open(filename, 'rb') as infile:

            block = infile.read(blocksize)

            while block:

                digest.update(block)

                block = infile.read(blocksize)

    except OSError as ex:

        raise AnsibleError(f"Error while accessing the file {filename!r}.") from ex

    return digest.hexdigest()





checksum = secure_hash

checksum_s = secure_hash_s





 

                                                                               

                                                                            

                                              

                                         

                                     

                                           

 

                                                              

 



def md5s(data):

    if not _md5:

        raise ValueError('MD5 not available.  Possibly running in FIPS mode')

    return secure_hash_s(data, _md5)





def md5(filename):

    if not _md5:

        raise ValueError('MD5 not available.  Possibly running in FIPS mode')

    return secure_hash(filename, _md5)

