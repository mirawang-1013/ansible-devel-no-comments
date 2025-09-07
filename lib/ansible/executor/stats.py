                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from collections.abc import MutableMapping



from ansible.utils.vars import merge_hash





class AggregateStats:

    



    def __init__(self):



        self.processed = {}

        self.failures = {}

        self.ok = {}

        self.dark = {}

        self.changed = {}

        self.skipped = {}

        self.rescued = {}

        self.ignored = {}



                                                             

        self.custom = {}



    def increment(self, what, host):

        



        self.processed[host] = 1

        prev = (getattr(self, what)).get(host, 0)

        getattr(self, what)[host] = prev + 1



    def decrement(self, what, host):

        _what = getattr(self, what)

        try:

            if _what[host] - 1 < 0:

                                                             

                raise KeyError("Don't be so negative")

            _what[host] -= 1

        except KeyError:

            _what[host] = 0



    def summarize(self, host):

        



        return dict(

            ok=self.ok.get(host, 0),

            failures=self.failures.get(host, 0),

            unreachable=self.dark.get(host, 0),

            changed=self.changed.get(host, 0),

            skipped=self.skipped.get(host, 0),

            rescued=self.rescued.get(host, 0),

            ignored=self.ignored.get(host, 0),

        )



    def set_custom_stats(self, which, what, host=None):

        



        if host is None:

            host = '_run'

        if host not in self.custom:

            self.custom[host] = {which: what}

        else:

            self.custom[host][which] = what



    def update_custom_stats(self, which, what, host=None):

        



        if host is None:

            host = '_run'

        if host not in self.custom or which not in self.custom[host]:

            return self.set_custom_stats(which, what, host)



                           

        if not isinstance(what, type(self.custom[host][which])):

            return None



        if isinstance(what, MutableMapping):

            self.custom[host][which] = merge_hash(self.custom[host][which], what)

        else:

                                                       

            self.custom[host][which] += what

