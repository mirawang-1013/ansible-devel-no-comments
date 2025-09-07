                                                  

                                                                                            



from __future__ import annotations



from ansible.module_utils.common.network import is_mac





class TestModule(object):

    def tests(self):

        return {

            'is_mac': is_mac,

        }

