                                                                                            



from __future__ import annotations



DOCUMENTATION = """
    name: lookup2
    author: Ansible Core Team
    short_description: hello test lookup
    description:
        - Hello test lookup.
    options: {}
"""



EXAMPLES = """
- minimal:
"""



RETURN = """
"""



from ansible.plugins.lookup import LookupBase





class LookupModule(LookupBase):



    def run(self, terms, variables=None, **kwargs):

        return []

