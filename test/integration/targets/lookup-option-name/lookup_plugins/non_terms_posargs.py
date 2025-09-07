from __future__ import annotations



from ansible.plugins.lookup import LookupBase





class LookupModule(LookupBase):

    

    def run(self, not_terms, variables=None, terms=None, **kwargs):                                    

        

        return [dict(not_terms=not_terms, terms=terms)]

