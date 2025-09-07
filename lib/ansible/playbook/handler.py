                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.errors import AnsibleAssertionError

from ansible.playbook.attribute import NonInheritableFieldAttribute

from ansible.playbook.task import Task





class Handler(Task):



    listen = NonInheritableFieldAttribute(isa='list', default=list, listof=(str,), static=True)



    def __init__(self, block=None, role=None, task_include=None):

        self.notified_hosts = []



        self.cached_name = False



        super(Handler, self).__init__(block=block, role=role, task_include=task_include)



    def __repr__(self):

        

        return "HANDLER: %s" % self.get_name()



    def _validate_listen(self, attr, name, value):

        new_value = self.get_validated_value(name, attr, value, None)

        if self._role is not None:

            for listener in new_value.copy():

                new_value.extend([

                    f"{self._role.get_name(include_role_fqcn=True)} : {listener}",

                    f"{self._role.get_name(include_role_fqcn=False)} : {listener}",

                ])

        setattr(self, name, new_value)



    @staticmethod

    def load(data, block=None, role=None, task_include=None, variable_manager=None, loader=None):

        t = Handler(block=block, role=role, task_include=task_include)

        return t.load_data(data, variable_manager=variable_manager, loader=loader)



    def notify_host(self, host):

        if not self.is_host_notified(host):

            self.notified_hosts.append(host)

            return True

        return False



    def remove_host(self, host):

        try:

            self.notified_hosts.remove(host)

        except ValueError:

            raise AnsibleAssertionError(

                f"Attempting to remove a notification on handler '{self}' for host '{host}' but it has not been notified."

            )



    def clear_hosts(self):

        self.notified_hosts = []



    def is_host_notified(self, host):

        return host in self.notified_hosts



    def serialize(self):

        result = super(Handler, self).serialize()

        result['is_handler'] = True

        return result

