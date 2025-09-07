                                                                                            



from __future__ import annotations



from ansible.utils.display import Display



display = Display()





def donothing(a):

    return a





class FilterModule(object):

    



    def filters(self):

        return {

            'donothing': donothing,

            'nodocs': donothing,

            'split': donothing,

            'b64decode': donothing,

        }

