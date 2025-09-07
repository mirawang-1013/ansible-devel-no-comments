                     



from __future__ import annotations



import datetime



                                                               

_ANSIBALLZ_WRAPPER = True



                                                                

                                                                             

                                                                           

                                                                            

                                                                     

 

                                      

                                      

 

                                                                                  

                                                               

 

                                                                     

                                                                    

                                                                                

                                                                                

                                                             

 

                                                                                 

                                                                               

                                                                                    

                                                                                            

                                                                                          

                                                                                         

                                                                                          

                                                                                      

                                                                          





def _ansiballz_main(

    zip_data: str,

    ansible_module: str,

    module_fqn: str,

    params: str,

    profile: str,

    date_time: datetime.datetime,

    extensions: dict[str, dict[str, object]],

    rlimit_nofile: int,

) -> None:

    import os

    import os.path



                                                                                                                      

                                                                                                                       

    try:

        os.getcwd()

    except OSError:

        try:

            os.chdir(os.path.expanduser('~'))

        except OSError:

            os.chdir('/')



    if rlimit_nofile:

        import resource



        existing_soft, existing_hard = resource.getrlimit(resource.RLIMIT_NOFILE)



                                                          

        requested_soft = min(existing_hard, rlimit_nofile)



        if requested_soft != existing_soft:

            try:

                resource.setrlimit(resource.RLIMIT_NOFILE, (requested_soft, existing_hard))

            except ValueError:

                                                                      

                pass



    import sys

    import __main__



                                                                                  

                                                                               

                                                                                

                                                                             

     

                     

                                    

                                       

                                                    

                                                      

                                  

                                                                       

                           

                                                          

                                                                        

                                                                                 

                                                                                 

                   

    scriptdir = None

    try:

        scriptdir = os.path.dirname(os.path.realpath(__main__.__file__))

    except (AttributeError, OSError):

                                                                   

                                                                            

                                                     

        pass



                                                                   

    excludes = {'', '.', scriptdir}

    sys.path = [p for p in sys.path if p not in excludes]



    import base64

    import shutil

    import tempfile

    import zipfile



    def invoke_module(modlib_path: str, json_params: bytes) -> None:

                                                                            

                                                                            

                                                                            

                                                                              

        z = zipfile.ZipFile(modlib_path, mode='a')



                                                                                

        sitecustomize = u'import sys\\nsys.path.insert(0,"%s")\\n' % modlib_path

        sitecustomize = sitecustomize.encode('utf-8')

                                                                       

                                                                    

        zinfo = zipfile.ZipInfo()

        zinfo.filename = 'sitecustomize.py'

        zinfo.date_time = date_time.utctimetuple()[:6]

        z.writestr(zinfo, sitecustomize)

        z.close()



                                                                                                       

                                         

        sys.path.insert(0, modlib_path)



        from ansible.module_utils._internal._ansiballz import _loader



        _loader.run_module(

            json_params=json_params,

            profile=profile,

            module_fqn=module_fqn,

            modlib_path=modlib_path,

            extensions=extensions,

        )



    def debug(command: str, modlib_path: str, json_params: bytes) -> None:

                                                                                  

                         

         

                                                                            

                                           

         

                                                                                         

                                            

                                                                                      

         

                                                                                  

                                 

                 

                                                                                                                         

                                                                                                                                          

                                                                                                                                    

                                                                                                                                

                 

         

                                                                                   

                                                                             

                        

                       

                                                                                                            

                                 

                                                                                       

         

                                                                                     

                                                                                        

                                                                                                     

                                                                                                            



                                                                          

        basedir = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'debug_dir')

        args_path = os.path.join(basedir, 'args')



        if command == 'explode':

                                                                               

                                                                                 

                                                                        

                         

            z = zipfile.ZipFile(modlib_path)

            for filename in z.namelist():

                if filename.startswith('/'):

                    raise Exception('Something wrong with this module zip file: should not contain absolute paths')



                dest_filename = os.path.join(basedir, filename)

                if dest_filename.endswith(os.path.sep) and not os.path.exists(dest_filename):

                    os.makedirs(dest_filename)

                else:

                    directory = os.path.dirname(dest_filename)

                    if not os.path.exists(directory):

                        os.makedirs(directory)

                    with open(dest_filename, 'wb') as writer:

                        writer.write(z.read(filename))



                                 

            with open(args_path, 'wb') as writer:

                writer.write(json_params)



            print('Module expanded into:')

            print(basedir)



        elif command == 'execute':

                                                                                

                                                                                

                                                                           



                                             

            sys.path.insert(0, basedir)



                                                                    

            with open(args_path, 'rb') as reader:

                json_params = reader.read()



            from ansible.module_utils._internal._ansiballz import _loader



            _loader.run_module(

                json_params=json_params,

                profile=profile,

                module_fqn=module_fqn,

                modlib_path=modlib_path,

                extensions=extensions,

            )



        else:

            print(f'FATAL: Unknown debug command {command!r}.  Doing nothing.')



     

                                                                     

     



    encoded_params = params.encode()



                                                               

                                                                        

                                                              

                                                                                            

                                                      

                                                                                                                                        

    temp_path = os.path.realpath(tempfile.mkdtemp(prefix='ansible_' + ansible_module + '_payload_'))



    try:

        zipped_mod = os.path.join(temp_path, 'ansible_' + ansible_module + '_payload.zip')



        with open(zipped_mod, 'wb') as modlib:

            modlib.write(base64.b64decode(zip_data))



        if len(sys.argv) == 2:

            debug(sys.argv[1], zipped_mod, encoded_params)

        else:

            invoke_module(zipped_mod, encoded_params)

    finally:

        shutil.rmtree(temp_path, ignore_errors=True)

