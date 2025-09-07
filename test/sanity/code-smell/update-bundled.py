                       

                           

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

"""
This test checks whether the libraries we're bundling are out of date and need to be synced with
a newer upstream release.
"""





from __future__ import annotations



import fnmatch

import json

import re

import sys

from ansible.module_utils.compat.version import LooseVersion



import packaging.specifiers



from ansible.module_utils.urls import open_url





BUNDLED_RE = re.compile(b'\\b_BUNDLED_METADATA\\b')





def get_bundled_libs(paths):

    

    bundled_libs = set()

    for filename in fnmatch.filter(paths, 'lib/ansible/compat/*/__init__.py'):

        bundled_libs.add(filename)



    bundled_libs.add('lib/ansible/module_utils/distro/__init__.py')

    bundled_libs.add('lib/ansible/module_utils/six/__init__.py')

    bundled_libs.add('lib/ansible/_internal/_wrapt.py')



    return bundled_libs





def get_files_with_bundled_metadata(paths):

    



    with_metadata = set()

    for path in paths:

        with open(path, 'rb') as f:

            body = f.read()



        if BUNDLED_RE.search(body):

            with_metadata.add(path)



    return with_metadata





def get_bundled_metadata(filename):

    

    with open(filename, 'r') as module:

        for line in module:

            if line.strip().startswith('# NOT_BUNDLED'):

                return None



            if line.strip().startswith('# CANT_UPDATE'):

                print(f'{filename} marked as CANT_UPDATE, so skipping. Manual check for CVEs required.')

                return None



            if line.strip().startswith('_BUNDLED_METADATA'):

                data = line[line.index('{') :].strip()

                break

        else:

            raise ValueError(

                'Unable to check bundled library for update. '

                'Please add _BUNDLED_METADATA dictionary to the library file with information on pypi name and bundled version.'

            )

        metadata = json.loads(data)

    return metadata





def get_latest_applicable_version(pypi_data, constraints=None):

    

    latest_version = "0"

    if constraints:

        version_specification = packaging.specifiers.SpecifierSet(constraints)

        for version in pypi_data['releases']:

            if version in version_specification:

                if LooseVersion(version) > LooseVersion(latest_version):

                    latest_version = version

    else:

        latest_version = pypi_data['info']['version']



    return latest_version





def main():

    



    paths = sys.argv[1:] or sys.stdin.read().splitlines()



    bundled_libs = get_bundled_libs(paths)

    files_with_bundled_metadata = get_files_with_bundled_metadata(paths)



    for filename in files_with_bundled_metadata.difference(bundled_libs):

        if filename.startswith('test/support/'):

            continue                                                               



        print(f'{filename}: ERROR: File contains _BUNDLED_METADATA but needs to be added to test/sanity/code-smell/update-bundled.py')



    for filename in bundled_libs:

        try:

            metadata = get_bundled_metadata(filename)

        except ValueError as e:

            print(f'{filename}: ERROR: {e}')

            continue

        except OSError as e:

            if e.errno == 2:

                print(

                    f'{filename}: ERROR: {e}. '

                    'Perhaps the bundled library has been removed or moved and the bundled library test needs to be modified as well?'

                )



        if metadata is None:

            continue



        pypi_fh = open_url('https://pypi.org/pypi/{0}/json'.format(metadata['pypi_name']))

        pypi_data = json.loads(pypi_fh.read().decode('utf-8'))



        constraints = metadata.get('version_constraints', None)

        latest_version = get_latest_applicable_version(pypi_data, constraints)



        if LooseVersion(metadata['version']) < LooseVersion(latest_version):

            name = metadata['pypi_name']

            version = metadata['version']

            url = f"https://pypi.org/pypi/{name}/json"



            print(f"{filename}: UPDATE {name} from {version} to {latest_version} {url}")





if __name__ == '__main__':

    main()

