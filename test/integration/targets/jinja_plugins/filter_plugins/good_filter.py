                                                

                                                                                            



from __future__ import annotations





class FilterModule:

    def filters(self):

        return {

            'hello': lambda x: 'Hello, %s!' % x,

        }

