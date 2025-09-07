                                    

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
    name: test
    plugin_type: inventory
    short_description: test inventory source
    extends_documentation_fragment:
        - inventory_cache
"""



from ansible.plugins.inventory import BaseInventoryPlugin, Cacheable

from ansible.template import trust_as_template





class InventoryModule(BaseInventoryPlugin, Cacheable):



    NAME = 'test'



    def populate(self, hosts):

        for host in list(hosts.keys()):

            self.inventory.add_host(host, group='all')



            for hostvar, hostval in hosts[host].items():

                self.inventory.set_variable(host, hostvar, hostval)



    def get_hosts(self):

        return dict(

            host1=dict(

                one='two',

                my_template=trust_as_template("{{ one }}"),

                verify='two',

            ),

            host2=dict(

                three='four',

                my_template=trust_as_template("{{ three }}"),

                verify='four',

            ),

        )



    def verify_file(self, path):

        return path.endswith('.inventoryconfig.yml')



    def parse(self, inventory, loader, path, cache=True):

        super(InventoryModule, self).parse(inventory, loader, path)



        self.load_cache_plugin()



        cache_key = self.get_cache_key(path)



                                                                                                  

                                     

        cache_setting = self.get_option('cache')



        attempt_to_read_cache = cache_setting and cache

        cache_needs_update = cache_setting and not cache



        results = {}



                                                                                                       

        if attempt_to_read_cache:

            try:

                results = self._cache[cache_key]

            except KeyError:

                                                                                                                                

                cache_needs_update = True



        if cache_needs_update:

            results = self.get_hosts()



                           

            self._cache[cache_key] = results



        self.populate(results)

