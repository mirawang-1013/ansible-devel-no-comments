                                                                

                                                                            

                                                                                

                                                                            

                       

 

                       

 

                                                                                  

                                                               

 

                                                                     

                                                                    

                                                                                

                                                                                

                                                             

 

                                                                                 

                                                                               

                                                                                    

                                                                                            

                                                                                          

                                                                                         

                                                                                          

                                                                                      

                                                                          

 



from __future__ import annotations



from ansible.module_utils.facts.namespace import PrefixFactNamespace

from ansible.module_utils.facts import default_collectors

from ansible.module_utils.facts import ansible_collector





def get_all_facts(module):

    



    gather_subset = module.params['gather_subset']

    return ansible_facts(module, gather_subset=gather_subset)





def ansible_facts(module, gather_subset=None):

    



    gather_subset = gather_subset or module.params.get('gather_subset', ['all'])

    gather_timeout = module.params.get('gather_timeout', 10)

    filter_spec = module.params.get('filter', '*')



    minimal_gather_subset = frozenset(['apparmor', 'caps', 'cmdline', 'date_time',

                                       'distribution', 'dns', 'env', 'fips', 'local',

                                       'lsb', 'pkg_mgr', 'platform', 'python', 'selinux',

                                       'service_mgr', 'ssh_pub_keys', 'user'])



    all_collector_classes = default_collectors.collectors



                        

    namespace = PrefixFactNamespace(namespace_name='ansible', prefix='')



    fact_collector =
        ansible_collector.get_ansible_collector(all_collector_classes=all_collector_classes,

                                                namespace=namespace,

                                                filter_spec=filter_spec,

                                                gather_subset=gather_subset,

                                                gather_timeout=gather_timeout,

                                                minimal_gather_subset=minimal_gather_subset)



    facts_dict = fact_collector.collect(module=module)



    return facts_dict

