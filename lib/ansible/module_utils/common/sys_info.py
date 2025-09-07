                                                                     

                                                             

                                                                                                          



from __future__ import annotations



import platform



from ansible.module_utils import distro

from ansible.module_utils.common._utils import get_all_subclasses





__all__ = ('get_distribution', 'get_distribution_version', 'get_platform_subclass')





def get_distribution():

    

    distribution = distro.id().capitalize()



    if platform.system() == 'Linux':

        if distribution == 'Amzn':

            distribution = 'Amazon'

        elif distribution == 'Rhel':

            distribution = 'Redhat'

        elif not distribution:

            distribution = 'OtherLinux'



    return distribution





def get_distribution_version():

    

    version = None



    needs_best_version = frozenset((

        u'centos',

        u'debian',

    ))



    version = distro.version()

    distro_id = distro.id()



    if version is not None:

        if distro_id in needs_best_version:

            version_best = distro.version(best=True)



                                                                               

                                                                            

                                                                                    

            if distro_id == u'centos':

                version = u'.'.join(version_best.split(u'.')[:2])



                                                                       

                                                                                   

                                                                      

            if distro_id == u'debian':

                version = version_best



    else:

        version = u''



    return version





def get_distribution_codename():

    

    codename = None

    if platform.system() == 'Linux':

                                                                          

                                                  

                                                                                                

        os_release_info = distro.os_release_info()

        codename = os_release_info.get('version_codename')



        if codename is None:

            codename = os_release_info.get('ubuntu_codename')



        if codename is None and distro.id() == 'ubuntu':

            lsb_release_info = distro.lsb_release_info()

            codename = lsb_release_info.get('codename')



        if codename is None:

            codename = distro.codename()

            if codename == u'':

                codename = None



    return codename





def get_platform_subclass(cls):

    

    this_platform = platform.system()

    distribution = get_distribution()



    subclass = None



                                                        

    if distribution is not None:

        for sc in get_all_subclasses(cls):

            if sc.distribution is not None and sc.distribution == distribution and sc.platform == this_platform:

                subclass = sc

    if subclass is None:

        for sc in get_all_subclasses(cls):

            if sc.platform == this_platform and sc.distribution is None:

                subclass = sc

    if subclass is None:

        subclass = cls



    return subclass

