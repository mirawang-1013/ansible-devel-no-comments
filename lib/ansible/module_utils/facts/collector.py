                                                                

                                                                            

                                                                                

                                                                            

                       

 

                       

 

                                                                                  

                                                               

 

                                                                     

                                                                    

                                                                                

                                                                                

                                                             

 

                                                                                 

                                                                               

                                                                                    

                                                                                            

                                                                                          

                                                                                         

                                                                                          

                                                                                      

                                                                          

 



from __future__ import annotations



from collections import defaultdict



import platform

import typing as t



from ansible.module_utils.facts import timeout





class CycleFoundInFactDeps(Exception):

    

    pass





class UnresolvedFactDep(ValueError):

    pass





class CollectorNotFoundError(KeyError):

    pass





class BaseFactCollector:

    _fact_ids = set()                    



    _platform = 'Generic'

    name = None                    

    required_facts = set()                    



    def __init__(self, collectors=None, namespace=None):

        

        self.collectors = collectors or []



                                                                              

                                                                           

        self.namespace = namespace



        self.fact_ids = set([self.name])

        self.fact_ids.update(self._fact_ids)



    @classmethod

    def platform_match(cls, platform_info):

        if platform_info.get('system', None) == cls._platform:

            return cls

        return None



    def _transform_name(self, key_name):

        if self.namespace:

            return self.namespace.transform(key_name)

        return key_name



    def _transform_dict_keys(self, fact_dict):

        



        if fact_dict is None:

            return {}

        for old_key in list(fact_dict.keys()):

            new_key = self._transform_name(old_key)

                                                                  

            fact_dict[new_key] = fact_dict.pop(old_key)

        return fact_dict



                                                                         

    def collect_with_namespace(self, module=None, collected_facts=None):

                                                         

        facts_dict = self.collect(module=module, collected_facts=collected_facts)

        if self.namespace:

            facts_dict = self._transform_dict_keys(facts_dict)

        return facts_dict



    def collect(self, module=None, collected_facts=None):

        

        facts_dict = {}

        return facts_dict





def get_collector_names(valid_subsets=None,

                        minimal_gather_subset=None,

                        gather_subset=None,

                        aliases_map=None,

                        platform_info=None):

    



                                

    gather_subset = gather_subset or ['all']



                                                  

    valid_subsets = valid_subsets or frozenset()



                                                                                  

    minimal_gather_subset = minimal_gather_subset or frozenset()



    aliases_map = aliases_map or defaultdict(set)



                                 

    additional_subsets = set()

    exclude_subsets = set()



                                                

                                                  

                                                           

                        

    gather_subset_with_min = ['min']

    gather_subset_with_min.extend(gather_subset)



                                                                            

    explicitly_added = set()



    for subset in gather_subset_with_min:

        subset_id = subset

        if subset_id == 'min':

            additional_subsets.update(minimal_gather_subset)

            continue

        if subset_id == 'all':

            additional_subsets.update(valid_subsets)

            continue

        if subset_id.startswith('!'):

            subset = subset[1:]

            if subset == 'min':

                exclude_subsets.update(minimal_gather_subset)

                continue

            if subset == 'all':

                exclude_subsets.update(valid_subsets - minimal_gather_subset)

                continue

            exclude = True

        else:

            exclude = False



        if exclude:

                                                          

            exclude_subsets.update(aliases_map.get(subset, set()))

            exclude_subsets.add(subset)

        else:

                                                                                             

                                                                

            if subset_id not in valid_subsets:

                raise TypeError("Bad subset '%s' given to Ansible. gather_subset options allowed: all, %s" %

                                (subset, ", ".join(sorted(valid_subsets))))



            explicitly_added.add(subset)

            additional_subsets.add(subset)



    if not additional_subsets:

        additional_subsets.update(valid_subsets)



    additional_subsets.difference_update(exclude_subsets - explicitly_added)



    return additional_subsets





def find_collectors_for_platform(all_collector_classes, compat_platforms):

    found_collectors = set()

    found_collectors_names = set()



                                                    

    for compat_platform in compat_platforms:

        platform_match = None

        for all_collector_class in all_collector_classes:



                                                                      

            platform_match = all_collector_class.platform_match(compat_platform)



            if not platform_match:

                continue



            primary_name = all_collector_class.name



            if primary_name not in found_collectors_names:

                found_collectors.add(all_collector_class)

                found_collectors_names.add(all_collector_class.name)



    return found_collectors





def build_fact_id_to_collector_map(collectors_for_platform):

    fact_id_to_collector_map = defaultdict(list)

    aliases_map = defaultdict(set)



    for collector_class in collectors_for_platform:

        primary_name = collector_class.name



        fact_id_to_collector_map[primary_name].append(collector_class)



        for fact_id in collector_class._fact_ids:

            fact_id_to_collector_map[fact_id].append(collector_class)

            aliases_map[primary_name].add(fact_id)



    return fact_id_to_collector_map, aliases_map





def select_collector_classes(collector_names, all_fact_subsets):

    seen_collector_classes = set()



    selected_collector_classes = []



    for collector_name in collector_names:

        collector_classes = all_fact_subsets.get(collector_name, [])

        for collector_class in collector_classes:

            if collector_class not in seen_collector_classes:

                selected_collector_classes.append(collector_class)

                seen_collector_classes.add(collector_class)



    return selected_collector_classes





def _get_requires_by_collector_name(collector_name, all_fact_subsets):

    required_facts = set()



    try:

        collector_classes = all_fact_subsets[collector_name]

    except KeyError:

        raise CollectorNotFoundError('Fact collector "%s" not found' % collector_name)

    for collector_class in collector_classes:

        required_facts.update(collector_class.required_facts)

    return required_facts





def find_unresolved_requires(collector_names, all_fact_subsets):

    

    unresolved = set()



    for collector_name in collector_names:

        required_facts = _get_requires_by_collector_name(collector_name, all_fact_subsets)

        for required_fact in required_facts:

            if required_fact not in collector_names:

                unresolved.add(required_fact)



    return unresolved





def resolve_requires(unresolved_requires, all_fact_subsets):

    new_names = set()

    failed = []

    for unresolved in unresolved_requires:

        if unresolved in all_fact_subsets:

            new_names.add(unresolved)

        else:

            failed.append(unresolved)



    if failed:

        raise UnresolvedFactDep('unresolved fact dep %s' % ','.join(failed))

    return new_names





def build_dep_data(collector_names, all_fact_subsets):

    dep_map = defaultdict(set)

    for collector_name in collector_names:

        collector_deps = set()

        for collector in all_fact_subsets[collector_name]:

            for dep in collector.required_facts:

                collector_deps.add(dep)

        dep_map[collector_name] = collector_deps

    return dep_map





def tsort(dep_map):

    sorted_list = []



    unsorted_map = dep_map.copy()



    while unsorted_map:

        acyclic = False

        for node, edges in list(unsorted_map.items()):

            for edge in edges:

                if edge in unsorted_map:

                    break

            else:

                acyclic = True

                del unsorted_map[node]

                sorted_list.append((node, edges))



        if not acyclic:

            raise CycleFoundInFactDeps('Unable to tsort deps, there was a cycle in the graph. sorted=%s' % sorted_list)



    return sorted_list





def _solve_deps(collector_names, all_fact_subsets):

    unresolved = collector_names.copy()

    solutions = collector_names.copy()



    while True:

        unresolved = find_unresolved_requires(solutions, all_fact_subsets)

        if unresolved == set():

            break



        new_names = resolve_requires(unresolved, all_fact_subsets)

        solutions.update(new_names)



    return solutions





def collector_classes_from_gather_subset(all_collector_classes=None,

                                         valid_subsets=None,

                                         minimal_gather_subset=None,

                                         gather_subset=None,

                                         gather_timeout=None,

                                         platform_info=None):

    



                                                       



    all_collector_classes = all_collector_classes or []



    minimal_gather_subset = minimal_gather_subset or frozenset()



    platform_info = platform_info or {'system': platform.system()}



    gather_timeout = gather_timeout or timeout.DEFAULT_GATHER_TIMEOUT



                                      

    timeout.GATHER_TIMEOUT = gather_timeout



    valid_subsets = valid_subsets or frozenset()



                                                                                     

                              

    aliases_map = defaultdict(set)



    compat_platforms = [platform_info, {'system': 'Generic'}]



    collectors_for_platform = find_collectors_for_platform(all_collector_classes, compat_platforms)



                                                                                        



                                                                                                                                       

    all_fact_subsets, aliases_map = build_fact_id_to_collector_map(collectors_for_platform)



    all_valid_subsets = frozenset(all_fact_subsets.keys())



                                                                                                                  

    collector_names = get_collector_names(valid_subsets=all_valid_subsets,

                                          minimal_gather_subset=minimal_gather_subset,

                                          gather_subset=gather_subset,

                                          aliases_map=aliases_map,

                                          platform_info=platform_info)



    complete_collector_names = _solve_deps(collector_names, all_fact_subsets)



    dep_map = build_dep_data(complete_collector_names, all_fact_subsets)



    ordered_deps = tsort(dep_map)

    ordered_collector_names = [x[0] for x in ordered_deps]



    selected_collector_classes = select_collector_classes(ordered_collector_names,

                                                          all_fact_subsets)



    return selected_collector_classes

