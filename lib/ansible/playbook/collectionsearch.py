                                      

                                                                                            



from __future__ import annotations



from ansible.playbook.attribute import FieldAttribute

from ansible.utils.collection_loader import AnsibleCollectionConfig

from ansible.utils.display import Display



display = Display()





def _ensure_default_collection(collection_list=None):

    default_collection = AnsibleCollectionConfig.default_collection



                                           

    if collection_list is None:

        collection_list = []



                                

    if default_collection and default_collection not in collection_list:

        collection_list.insert(0, default_collection)



                                                                                         

    if collection_list and 'ansible.builtin' not in collection_list and 'ansible.legacy' not in collection_list:

        collection_list.append('ansible.legacy')



    return collection_list





class CollectionSearch:



                                                                      

    collections = FieldAttribute(isa='list', listof=(str,), priority=100, default=_ensure_default_collection, always_post_validate=True, static=True)



    def _load_collections(self, attr, ds):

                                                                              

                                                                 

        ds = self.get_validated_value('collections', self.fattributes.get('collections'), ds, None)



                                                                                      

        _ensure_default_collection(collection_list=ds)



        if not ds:                                                           

            return None



        return ds

