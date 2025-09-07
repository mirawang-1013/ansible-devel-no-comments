                                                

                                                                                            

                                         



from __future__ import annotations



import typing as t



from ansible.module_utils.facts.utils import get_file_content



from ansible.module_utils.facts.collector import BaseFactCollector





class FipsFactCollector(BaseFactCollector):

    name = 'fips'

    _fact_ids = set()                    



    def collect(self, module=None, collected_facts=None):

                                                       

        fips_facts = {

            'fips': False

        }

        if get_file_content('/proc/sys/crypto/fips_enabled') == '1':

            fips_facts['fips'] = True

        return fips_facts

