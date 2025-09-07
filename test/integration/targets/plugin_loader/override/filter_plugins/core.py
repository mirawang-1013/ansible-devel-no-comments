from __future__ import annotations





def do_flag(myval):

    return 'flagged'





class FilterModule(object):

    



    def filters(self):

        return {

                              

            'flag': do_flag,

            'flatten': do_flag,

        }

