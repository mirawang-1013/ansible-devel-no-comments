                        

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from os.path import isdir, isfile, isabs, exists, lexists, islink, samefile, ismount





class TestModule(object):

    



    def tests(self):

        return {

                          

            'directory': isdir,

            'is_dir': isdir,

            'file': isfile,

            'is_file': isfile,

            'link': islink,

            'is_link': islink,

            'exists': exists,

            'link_exists': lexists,



                          

            'abs': isabs,

            'is_abs': isabs,

            'same_file': samefile,

            'is_same_file': samefile,

            'mount': ismount,

            'is_mount': ismount,

        }

