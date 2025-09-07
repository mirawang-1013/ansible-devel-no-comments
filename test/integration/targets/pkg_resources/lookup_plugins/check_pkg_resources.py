

from __future__ import annotations



                                     

try:

    from pkg_resources import Requirement                                 

except ImportError:

    Requirement = None



from ansible.plugins.lookup import LookupBase





class LookupModule(LookupBase):

    def run(self, terms, variables=None, **kwargs):

        return []

