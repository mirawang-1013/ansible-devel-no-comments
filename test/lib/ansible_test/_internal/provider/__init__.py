



from __future__ import annotations



import abc

import os

import typing as t



from ..util import (

    ApplicationError,

    get_subclasses,

)





def get_path_provider_classes[TPathProvider: PathProvider](provider_type: t.Type[TPathProvider]) -> list[t.Type[TPathProvider]]:

    

    return sorted(get_subclasses(provider_type), key=lambda subclass: (subclass.priority, subclass.__name__))





def find_path_provider[TPathProvider: PathProvider](

    provider_type: t.Type[TPathProvider],

    provider_classes: list[t.Type[TPathProvider]],

    path: str,

    walk: bool,

) -> TPathProvider:

    

    sequences = sorted(set(pc.sequence for pc in provider_classes if pc.sequence > 0))



    for sequence in sequences:

        candidate_path = path

        tier_classes = [pc for pc in provider_classes if pc.sequence == sequence]



        while True:

            for provider_class in tier_classes:

                if provider_class.is_content_root(candidate_path):

                    return provider_class(candidate_path)



            if not walk:

                break



            parent_path = os.path.dirname(candidate_path)



            if parent_path == candidate_path:

                break



            candidate_path = parent_path



    raise ProviderNotFoundForPath(provider_type, path)





class ProviderNotFoundForPath(ApplicationError):

    



    def __init__(self, provider_type: t.Type, path: str) -> None:

        super().__init__('No %s found for path: %s' % (provider_type.__name__, path))



        self.provider_type = provider_type

        self.path = path





class PathProvider(metaclass=abc.ABCMeta):

    



    sequence = 500

    priority = 500



    def __init__(self, root: str) -> None:

        self.root = root



    @staticmethod

    @abc.abstractmethod

    def is_content_root(path: str) -> bool:

        

