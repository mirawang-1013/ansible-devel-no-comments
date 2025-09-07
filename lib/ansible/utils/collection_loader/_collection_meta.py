                          

                                                                                            



                                                                                

                                                                                                                 



from __future__ import annotations



from collections.abc import Mapping





def _meta_yml_to_dict(yaml_string_data: bytes | str, content_id):

    

                                                                      



                                                                                                                        

                                                                                                                                    

    import yaml



    try:

        from yaml import CBaseLoader as BaseLoader

    except (ImportError, AttributeError):

        from yaml import BaseLoader                            



                                                            

                                                                                       

    routing_dict = yaml.load(yaml_string_data, Loader=BaseLoader)

    if not routing_dict:

        routing_dict = {}

    if not isinstance(routing_dict, Mapping):

        raise ValueError('collection metadata must be an instance of Python Mapping')

    return routing_dict

