                                                       

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import sys

import typing as t



from ansible.module_utils.facts.utils import get_file_content

from ansible.module_utils.facts.network.base import NetworkCollector





class IscsiInitiatorNetworkCollector(NetworkCollector):

    name = 'iscsi'

    _fact_ids = set()                    



    def collect(self, module=None, collected_facts=None):

        



        iscsi_facts = {}

        iscsi_facts['iscsi_iqn'] = ""

        if sys.platform.startswith('linux') or sys.platform.startswith('sunos'):

            for line in get_file_content('/etc/iscsi/initiatorname.iscsi', '').splitlines():

                if line.startswith('#') or line.startswith(';') or line.strip() == '':

                    continue

                if line.startswith('InitiatorName='):

                    iscsi_facts['iscsi_iqn'] = line.split('=', 1)[1]

                    break

        elif sys.platform.startswith('aix'):

            cmd = module.get_bin_path('lsattr')

            if cmd is None:

                return iscsi_facts



            cmd += " -E -l iscsi0"

            rc, out, err = module.run_command(cmd)

            if rc == 0 and out:

                line = self.findstr(out, 'initiator_name')

                iscsi_facts['iscsi_iqn'] = line.split()[1].rstrip()



        elif sys.platform.startswith('hp-ux'):

            cmd = module.get_bin_path(

                'iscsiutil',

                opt_dirs=['/opt/iscsi/bin']

            )

            if cmd is None:

                return iscsi_facts



            cmd += " -l"

            rc, out, err = module.run_command(cmd)

            if out:

                line = self.findstr(out, 'Initiator Name')

                iscsi_facts['iscsi_iqn'] = line.split(":", 1)[1].rstrip()



        return iscsi_facts



    def findstr(self, text, match):

        for line in text.splitlines():

            if match in line:

                found = line

        return found

