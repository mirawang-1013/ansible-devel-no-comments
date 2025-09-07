                       

                                                          

                                                  

                               

                                                                                            



from __future__ import annotations



import pytest



from unittest.mock import patch



import builtins



                        

from ansible.module_utils.common.sys_info import get_distribution

from ansible.module_utils.common.sys_info import get_distribution_version

from ansible.module_utils.common.sys_info import get_platform_subclass





realimport = builtins.__import__





@pytest.fixture

def platform_linux(mocker):

    mocker.patch('platform.system', return_value='Linux')





 

                        

 



@pytest.mark.parametrize(

    ('system', 'dist'),

    (

        ('Darwin', 'Darwin'),

        ('SunOS', 'Solaris'),

        ('FreeBSD', 'Freebsd'),

    ),

)

def test_get_distribution_not_linux(system, dist, mocker):

    

    mocker.patch('platform.system', return_value=system)

    mocker.patch('ansible.module_utils.common.sys_info.distro.id', return_value=dist)

    assert get_distribution() == dist





@pytest.mark.usefixtures("platform_linux")

class TestGetDistribution:

    

    def test_distro_known(self):

        with patch('ansible.module_utils.distro.id', return_value="alpine"):

            assert get_distribution() == "Alpine"



        with patch('ansible.module_utils.distro.id', return_value="arch"):

            assert get_distribution() == "Arch"



        with patch('ansible.module_utils.distro.id', return_value="centos"):

            assert get_distribution() == "Centos"



        with patch('ansible.module_utils.distro.id', return_value="clear-linux-os"):

            assert get_distribution() == "Clear-linux-os"



        with patch('ansible.module_utils.distro.id', return_value="coreos"):

            assert get_distribution() == "Coreos"



        with patch('ansible.module_utils.distro.id', return_value="debian"):

            assert get_distribution() == "Debian"



        with patch('ansible.module_utils.distro.id', return_value="flatcar"):

            assert get_distribution() == "Flatcar"



        with patch('ansible.module_utils.distro.id', return_value="linuxmint"):

            assert get_distribution() == "Linuxmint"



        with patch('ansible.module_utils.distro.id', return_value="opensuse"):

            assert get_distribution() == "Opensuse"



        with patch('ansible.module_utils.distro.id', return_value="oracle"):

            assert get_distribution() == "Oracle"



        with patch('ansible.module_utils.distro.id', return_value="raspian"):

            assert get_distribution() == "Raspian"



        with patch('ansible.module_utils.distro.id', return_value="rhel"):

            assert get_distribution() == "Redhat"



        with patch('ansible.module_utils.distro.id', return_value="ubuntu"):

            assert get_distribution() == "Ubuntu"



        with patch('ansible.module_utils.distro.id', return_value="virtuozzo"):

            assert get_distribution() == "Virtuozzo"



        with patch('ansible.module_utils.distro.id', return_value="foo"):

            assert get_distribution() == "Foo"



    def test_distro_unknown(self):

        with patch('ansible.module_utils.distro.id', return_value=""):

            assert get_distribution() == "OtherLinux"



    def test_distro_amazon_linux_short(self):

        with patch('ansible.module_utils.distro.id', return_value="amzn"):

            assert get_distribution() == "Amazon"



    def test_distro_amazon_linux_long(self):

        with patch('ansible.module_utils.distro.id', return_value="amazon"):

            assert get_distribution() == "Amazon"





 

                                

 



@pytest.mark.parametrize(

    ('system', 'version'),

    (

        ('Darwin', '19.6.0'),

        ('SunOS', '11.4'),

        ('FreeBSD', '12.1'),

    ),

)

def test_get_distribution_version_not_linux(mocker, system, version):

    

    mocker.patch('platform.system', return_value=system)

    mocker.patch('ansible.module_utils.common.sys_info.distro.version', return_value=version)

    assert get_distribution_version() == version





@pytest.mark.usefixtures("platform_linux")

def test_distro_found():

    with patch('ansible.module_utils.distro.version', return_value="1"):

        assert get_distribution_version() == "1"





 

                                 

 



class TestGetPlatformSubclass:

    class LinuxTest:

        pass



    class Foo(LinuxTest):

        platform = "Linux"

        distribution = None



    class Bar(LinuxTest):

        platform = "Linux"

        distribution = "Bar"



    def test_not_linux(self):

                                                                      

        with patch('platform.system', return_value="Foo"):

            with patch('ansible.module_utils.common.sys_info.get_distribution', return_value=None):

                assert get_platform_subclass(self.LinuxTest) is self.LinuxTest



    @pytest.mark.usefixtures("platform_linux")

    def test_get_distribution_none(self):

                                                                    

        with patch('ansible.module_utils.common.sys_info.get_distribution', return_value=None):

            assert get_platform_subclass(self.LinuxTest) is self.Foo



    @pytest.mark.usefixtures("platform_linux")

    def test_get_distribution_found(self):

                                                        

        with patch('ansible.module_utils.common.sys_info.get_distribution', return_value="Bar"):

            assert get_platform_subclass(self.LinuxTest) is self.Bar

