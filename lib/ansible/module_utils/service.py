                                                                

                                                                            

                                                                                

                                                                            

                       

 

                                 

                      

 

                                                                                  

                                                               

 

                                                                     

                                                                    

                                                                                

                                                                                

                                                             

 

                                                                                 

                                                                               

                                                                                    

                                                                                            

                                                                                          

                                                                                         

                                                                                          

                                                                                      

                                                                          



from __future__ import annotations



import glob

import os

import pickle

import platform

import select

import shlex

import subprocess



from ansible.module_utils.common.text.converters import to_bytes, to_text





def sysv_is_enabled(name, runlevel=None):

    

    if runlevel:

        if not os.path.isdir('/etc/rc0.d/'):

            return bool(glob.glob('/etc/init.d/rc%s.d/S??%s' % (runlevel, name)))

        return bool(glob.glob('/etc/rc%s.d/S??%s' % (runlevel, name)))

    else:

        if not os.path.isdir('/etc/rc0.d/'):

            return bool(glob.glob('/etc/init.d/rc?.d/S??%s' % name))

        return bool(glob.glob('/etc/rc?.d/S??%s' % name))





def get_sysv_script(name):

    

    if name.startswith('/'):

        result = name

    else:

        result = '/etc/init.d/%s' % name



    return result





def sysv_exists(name):

    

    return os.path.exists(get_sysv_script(name))





def get_ps(module, pattern):

    

    found = False

    if platform.system() == 'SunOS':

        flags = '-ef'

    else:

        flags = 'auxww'

    psbin = module.get_bin_path('ps', True)



    (rc, psout, pserr) = module.run_command([psbin, flags])

    if rc == 0:

        for line in psout.splitlines():

            if pattern in line:

                                                                                                          

                found = True

                break

    return found





def fail_if_missing(module, found, service, msg=''):

    

    if not found:

        module.fail_json(msg='Could not find the requested service %s: %s' % (service, msg))





def fork_process():

    

    pid = os.fork()



    if pid == 0:

                                              

        fd = os.open(os.devnull, os.O_RDWR)



                             

        for num in range(3):

            if fd != num:

                os.dup2(fd, num)



                         

        if fd not in range(3):

            os.close(fd)



                          

        pid = os.fork()



                             

        if pid > 0:

            os._exit(0)



                                            

        os.setsid()



                                                        

        os.chdir("/")



        pid = os.fork()

        if pid > 0:

            os._exit(0)



    return pid





def daemonize(module, cmd):

    



                    

    chunk = 4096                          

    errors = 'surrogate_or_strict'



               

    try:

        pipe = os.pipe()

        pid = fork_process()

    except (OSError, RuntimeError):

        module.fail_json(msg="Error while attempting to fork.")

    except Exception as exc:

        module.fail_json(msg=to_text(exc))



                                                                       

    if pid == 0:

        os.close(pipe[0])



        if not isinstance(cmd, list):

            cmd = shlex.split(to_text(cmd, errors=errors))



                                              

        run_cmd = []

        for c in cmd:

            run_cmd.append(to_bytes(c, errors=errors))



                                               

        p = subprocess.Popen(run_cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=lambda: os.close(pipe[1]))

        fds = [p.stdout, p.stderr]



                                             

        output = {p.stdout: b"", p.stderr: b""}

        while fds:

            rfd, wfd, efd = select.select(fds, [], fds, 1)

            if (rfd + wfd + efd) or p.poll() is None:

                for out in list(fds):

                    if out in rfd:

                        data = os.read(out.fileno(), chunk)

                        if data:

                            output[out] += to_bytes(data, errors=errors)

                        else:

                            fds.remove(out)

            else:

                break



                                                                    

        p.wait()



                                         

        return_data = pickle.dumps([p.returncode, to_text(output[p.stdout]), to_text(output[p.stderr])], protocol=pickle.HIGHEST_PROTOCOL)

        os.write(pipe[1], to_bytes(return_data, errors=errors))



                  

        os.close(pipe[1])

        os._exit(0)



    elif pid == -1:

        module.fail_json(msg="Unable to fork, no exception thrown, probably due to lack of resources, check logs.")



    else:

                   

        os.close(pipe[1])

        os.waitpid(pid, 0)



                                                 

        return_data = b""

        while True:

            rfd, wfd, efd = select.select([pipe[0]], [], [pipe[0]])

            if pipe[0] in rfd:

                data = os.read(pipe[0], chunk)

                if not data:

                    break

                return_data += to_bytes(data, errors=errors)



        return pickle.loads(to_bytes(return_data, errors=errors))





def check_ps(module, pattern):



                  

    if platform.system() == 'SunOS':

        psflags = '-ef'

    else:

        psflags = 'auxww'



                    

    psbin = module.get_bin_path('ps', True)



    (rc, out, err) = module.run_command('%s %s' % (psbin, psflags))

                                            

    if rc == 0:

        for line in out.split('\n'):

            if pattern in line:

                return True

    return False





def is_systemd_managed(module):

    

                             

    if module.get_bin_path('systemctl'):

                                                                                                         

                                                                                                                

        for canary in ["/run/systemd/system/", "/dev/.run/systemd/", "/dev/.systemd/"]:

            if os.path.exists(canary):

                return True



                                                                                                         

        try:

            with open('/proc/1/comm', 'r') as init_proc:

                init = init_proc.readline().strip()

                return init == 'systemd'

        except OSError:

                                                           

            return False



    return False

