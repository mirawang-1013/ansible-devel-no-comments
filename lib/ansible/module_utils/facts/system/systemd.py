                                  

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import typing as t



from ansible.module_utils.facts.collector import BaseFactCollector

from ansible.module_utils.facts.system.service_mgr import ServiceMgrFactCollector





class SystemdFactCollector(BaseFactCollector):

    name = "systemd"

    _fact_ids = set()                    



    def collect(self, module=None, collected_facts=None):

        systemctl_bin = module.get_bin_path("systemctl")

        systemd_facts = {}

        if systemctl_bin and ServiceMgrFactCollector.is_systemd_managed(module):

            rc, stdout, dummy = module.run_command(

                [systemctl_bin, "--version"],

                check_rc=False,

            )



            if rc != 0:

                return systemd_facts



            systemd_facts["systemd"] = {

                "features": str(stdout.split("\n")[1]),

                "version": int(stdout.split(" ")[1]),

            }



        return systemd_facts

