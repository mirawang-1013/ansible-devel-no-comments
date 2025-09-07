                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import fcntl

import os





def get_file_content(path, default=None, strip=True):

    

    data = default

    if os.path.exists(path) and os.access(path, os.R_OK):

        datafile = None

        try:

            datafile = open(path)

            try:

                                                                               

                fd = datafile.fileno()

                flag = fcntl.fcntl(fd, fcntl.F_GETFL)

                fcntl.fcntl(fd, fcntl.F_SETFL, flag | os.O_NONBLOCK)

            except Exception:

                pass                                                      



                                    

            data = datafile.read()



            if strip:

                data = data.strip()



            if len(data) == 0:

                data = default



        except Exception:

                                                                                                        

            pass

        finally:

            if datafile is not None:

                datafile.close()



    return data





def get_file_lines(path, strip=True, line_sep=None):

    

    data = get_file_content(path, strip=strip)

    if data:

        if line_sep is None:

            ret = data.splitlines()

        else:

            if len(line_sep) == 1:

                ret = data.rstrip(line_sep).split(line_sep)

            else:

                ret = data.split(line_sep)

    else:

        ret = []

    return ret





def get_mount_size(mountpoint):

    mount_size = {}



    try:

        statvfs_result = os.statvfs(mountpoint)

        mount_size['size_total'] = statvfs_result.f_frsize * statvfs_result.f_blocks

        mount_size['size_available'] = statvfs_result.f_frsize * (statvfs_result.f_bavail)



                                    

        mount_size['block_size'] = statvfs_result.f_bsize

        mount_size['block_total'] = statvfs_result.f_blocks

        mount_size['block_available'] = statvfs_result.f_bavail

        mount_size['block_used'] = mount_size['block_total'] - mount_size['block_available']



                                    

        mount_size['inode_total'] = statvfs_result.f_files

        mount_size['inode_available'] = statvfs_result.f_favail

        mount_size['inode_used'] = mount_size['inode_total'] - mount_size['inode_available']

    except OSError:

        pass



    return mount_size

