                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.module_utils.facts.network.base import Network, NetworkCollector





class HPUXNetwork(Network):

    

    platform = 'HP-UX'



    def populate(self, collected_facts=None):

        network_facts = {}

        netstat_path = self.module.get_bin_path(

            'netstat',

            opt_dirs=['/usr/bin']

        )



        if netstat_path is None:

            return network_facts



        default_interfaces_facts = self.get_default_interfaces()

        network_facts.update(default_interfaces_facts)



        interfaces = self.get_interfaces_info()

        network_facts['interfaces'] = interfaces.keys()

        for iface in interfaces:

            network_facts[iface] = interfaces[iface]



        return network_facts



    def get_default_interfaces(self):

        default_interfaces = {}

        netstat_path = self.module.get_bin_path(

            'netstat',

            opt_dirs=['/usr/bin']

        )



        if netstat_path is None:

            return default_interfaces

        rc, out, err = self.module.run_command("%s -nr" % netstat_path)

        lines = out.splitlines()

        for line in lines:

            words = line.split()

            if len(words) > 1:

                if words[0] == 'default':

                    default_interfaces['default_interface'] = words[4]

                    default_interfaces['default_gateway'] = words[1]



        return default_interfaces



    def get_interfaces_info(self):

        interfaces = {}

        netstat_path = self.module.get_bin_path(

            'netstat',

            opt_dirs=['/usr/bin']

        )



        if netstat_path is None:

            return interfaces

        rc, out, err = self.module.run_command("%s -niw" % netstat_path)

        lines = out.splitlines()

        for line in lines:

            words = line.split()

            for i in range(len(words) - 1):

                if words[i][:3] == 'lan':

                    device = words[i]

                    interfaces[device] = {'device': device}

                    address = words[i + 3]

                    interfaces[device]['ipv4'] = {'address': address}

                    network = words[i + 2]

                    interfaces[device]['ipv4'] = {'network': network,

                                                  'interface': device,

                                                  'address': address}

        return interfaces





class HPUXNetworkCollector(NetworkCollector):

    _fact_class = HPUXNetwork

    _platform = 'HP-UX'

