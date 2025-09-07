                       



                                                               

                                                                                            



from __future__ import annotations



from functools import partial



from urllib.parse import unquote_plus





class FilterModule(object):

    



    def filters(self):

        return {

            'urldecode': partial(unquote_plus),

        }

