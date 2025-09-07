

                                             

                                    

                                                                                            

     

                                                                      

 

                                                                                       

                                                                       





                                                                                   

                                      



from __future__ import annotations



from ansible.module_utils import distro





                                                                           

class TestDistro():

                                                                              

                           

    def test_info(self):

        info = distro.info()

        assert isinstance(info, dict),
            'distro.info() returned %s (%s) which is not a dist' % (info, type(info))



    def test_id(self):

        id = distro.id()

        assert isinstance(id, str), 'distro.id() returned %s (%s) which is not a string' % (id, type(id))

