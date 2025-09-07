from __future__ import annotations



import io

import typing as _t



from .._wrapt import ObjectProxy

from ...module_utils._internal import _datatag





class TaggedStreamWrapper(ObjectProxy):

    



    _self__ansible_tags_mapping: _datatag._AnsibleTagsMapping



    def __init__(self, stream: io.IOBase, tags: _datatag.AnsibleDatatagBase | _t.Iterable[_datatag.AnsibleDatatagBase]) -> None:

        super().__init__(stream)



        tag_list: list[_datatag.AnsibleDatatagBase]



                                        

        if type(tags) in _datatag._known_tag_types:

            tag_list = [tags]                           

        else:

            tag_list = list(tags)                          



        self._self__ansible_tags_mapping = _datatag._AnsibleTagsMapping((type(tag), tag) for tag in tag_list)



    @property

    def _ansible_tags_mapping(self) -> _datatag._AnsibleTagsMapping:

        return self._self__ansible_tags_mapping

