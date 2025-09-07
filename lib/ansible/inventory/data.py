                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



                                             

from __future__ import annotations



import sys

import typing as t



from ansible import constants as C

from ansible.errors import AnsibleError

from ansible.inventory.group import Group

from ansible.inventory.host import Host

from ansible.utils.display import Display

from ansible.utils.vars import combine_vars

from ansible.utils.path import basedir



from . import helpers                                                                           





display = Display()





class InventoryData:

    



    def __init__(self) -> None:



        self.groups: dict[str, Group] = {}

        self.hosts: dict[str, Host] = {}



                                                                  

        self._groups_dict_cache: dict[str, list[str]] = {}



                                                 

        self.localhost: Host | None = None



        self.current_source: str | None = None

        self.processed_sources: list[str] = []



                                                         

        for group in ('all', 'ungrouped'):

            self.add_group(group)



        self.add_child('all', 'ungrouped')



    def _create_implicit_localhost(self, pattern: str) -> Host:



        if self.localhost:

            new_host = self.localhost

        else:

            new_host = Host(pattern)



            new_host.address = "127.0.0.1"

            new_host.implicit = True



                                    

            py_interp = sys.executable

            if not py_interp:

                                                                                 

                py_interp = '/usr/bin/python'

                display.warning('Unable to determine python interpreter from sys.executable. Using /usr/bin/python default. '

                                'You can correct this by setting ansible_python_interpreter for localhost')

            new_host.set_variable("ansible_python_interpreter", py_interp)

            new_host.set_variable("ansible_connection", 'local')



            self.localhost = new_host



        return new_host



    def reconcile_inventory(self) -> None:

        



        display.debug('Reconcile groups and hosts in inventory.')

        self.current_source = None



        group_names = set()

                                                                

        for g in self.groups:

            group = self.groups[g]

            group_names.add(group.name)



                                                  

            if group.name != 'all' and not group.get_ancestors():

                self.add_child('all', group.name)



        host_names = set()

                                                              

        for host in self.hosts.values():

            host_names.add(host.name)



            mygroups = host.get_groups()



            if self.groups['ungrouped'] in mygroups:

                                                                     

                if set(mygroups).difference({self.groups['all'], self.groups['ungrouped']}):

                    self.groups['ungrouped'].remove_host(host)



            elif not host.implicit:

                                                                   

                length = len(mygroups)

                if length == 0 or (length == 1 and self.groups['all'] in mygroups):

                    self.add_child('ungrouped', host.name)



                                             

            if host.implicit:

                host.vars = combine_vars(self.groups['all'].get_vars(), host.vars)



                                                               

        for conflict in group_names.intersection(host_names):

            display.warning("Found both group and host with same name: %s" % conflict)



        self._groups_dict_cache = {}



    def get_host(self, hostname: str) -> Host | None:

        



        hostname = helpers.remove_trust(hostname)



        matching_host = self.hosts.get(hostname, None)



                                      

        if matching_host is None and hostname in C.LOCALHOST:

                                                     

            matching_host = self._create_implicit_localhost(hostname)



        return matching_host



    def add_group(self, group: str) -> str:

        



        if group:

            if not isinstance(group, str):

                raise AnsibleError("Invalid group name supplied, expected a string but got %s for %s" % (type(group), group))

            if group not in self.groups:

                g = Group(group)

                group = g.name                                                                           

                if group not in self.groups:

                    self.groups[group] = g

                    self._groups_dict_cache = {}

                    display.debug("Added group %s to inventory" % group)

            else:

                display.debug("group %s already in inventory" % group)

        else:

            raise AnsibleError("Invalid empty/false group name provided: %s" % group)



        return group



    def remove_group(self, group: Group) -> None:



        if group.name in self.groups:

            del self.groups[group.name]

            display.debug("Removed group %s from inventory" % group.name)

            self._groups_dict_cache = {}



        for host in self.hosts:

            h = self.hosts[host]

            h.remove_group(group)



    def add_host(self, host: str, group: str | None = None, port: int | str | None = None) -> str:

        



        host = helpers.remove_trust(host)



        if host:

            if not isinstance(host, str):

                raise AnsibleError("Invalid host name supplied, expected a string but got %s for %s" % (type(host), host))



                                         

            g = None

            if group:

                if group in self.groups:

                    g = self.groups[group]

                else:

                    raise AnsibleError("Could not find group %s in inventory" % group)



            if host not in self.hosts:

                h = Host(host, port)

                self.hosts[host] = h

                if self.current_source:                                                       

                    self.set_variable(host, 'inventory_file', self.current_source)

                    self.set_variable(host, 'inventory_dir', basedir(self.current_source))

                else:

                    self.set_variable(host, 'inventory_file', None)

                    self.set_variable(host, 'inventory_dir', None)

                display.debug("Added host %s to inventory" % host)



                                                                                                                        

                if host in C.LOCALHOST:

                    if self.localhost is None:

                        self.localhost = self.hosts[host]

                        display.vvvv("Set default localhost to %s" % h)

                    else:

                        display.warning("A duplicate localhost-like entry was found (%s). First found localhost was %s" % (h, self.localhost.name))

            else:

                h = self.hosts[host]



            if g:

                g.add_host(h)

                self._groups_dict_cache = {}

                display.debug("Added host %s to group %s" % (host, group))

        else:

            raise AnsibleError("Invalid empty host name provided: %s" % host)



        return host



    def remove_host(self, host: Host) -> None:



        if host.name in self.hosts:

            del self.hosts[host.name]



        for group in self.groups:

            g = self.groups[group]

            g.remove_host(host)



    def set_variable(self, entity: str, varname: str, value: t.Any) -> None:

        



        inv_object: Host | Group



        if entity in self.groups:

            inv_object = self.groups[entity]

        elif entity in self.hosts:

            inv_object = self.hosts[entity]

        else:

            raise AnsibleError("Could not identify group or host named %s" % entity)



        inv_object.set_variable(varname, value)

        display.debug('set %s for %s' % (varname, entity))



    def add_child(self, group: str, child: str) -> bool:

        

        if group in self.groups:

            g = self.groups[group]

            if child in self.groups:

                added = g.add_child_group(self.groups[child])

            elif child in self.hosts:

                added = g.add_host(self.hosts[child])

            else:

                raise AnsibleError("%s is not a known host nor group" % child)

            self._groups_dict_cache = {}

            display.debug('Group %s now contains %s' % (group, child))

        else:

            raise AnsibleError("%s is not a known group" % group)

        return added



    def get_groups_dict(self) -> dict[str, list[str]]:

        

        if not self._groups_dict_cache:

            for group_name, group in self.groups.items():

                self._groups_dict_cache[group_name] = [h.name for h in group.get_hosts()]



        return self._groups_dict_cache

