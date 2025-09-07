                                                                                            



from __future__ import annotations



from ansible.utils.display import Display



display = Display()





def nochange(a):

    return a





class FilterModule(object):

    



    def filters(self):

        return {

            'noop': nochange,

            'nested': nochange,

        }

