                       

                                    

                                                                                            



from __future__ import annotations





import logging

import sys





def test_logger():

    



                                                    

    for loaded in list(sys.modules.keys()):

        if 'ansible' in loaded:

            del sys.modules[loaded]



                                      

    from ansible import constants as C

    C.DEFAULT_LOG_PATH = '/dev/null'



                       

    from ansible.utils.display import logger



    assert logger.root.level != logging.DEBUG





def test_empty_logger():

                                                    

    for loaded in list(sys.modules.keys()):

        if 'ansible' in loaded:

            del sys.modules[loaded]



                                      

    from ansible import constants as C

    C.DEFAULT_LOG_PATH = ''



                       

    from ansible.utils.display import logger



    assert logger is None

