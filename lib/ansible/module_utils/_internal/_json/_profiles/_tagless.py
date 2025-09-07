



from __future__ import annotations as _annotations



import datetime as _datetime

import functools as _functools



from ... import _datatag

from .. import _profiles





class _Profile(_profiles._JSONSerializationProfile["Encoder", "Decoder"]):

    @classmethod

    def post_init(cls) -> None:

        cls.serialize_map = {

                                                                                                               

            set: cls.serialize_as_list,

            tuple: cls.serialize_as_list,

            _datetime.date: cls.serialize_as_isoformat,

            _datetime.time: cls.serialize_as_isoformat,

            _datetime.datetime: cls.serialize_as_isoformat,

                                                                                                                                                     

            _datatag._AnsibleTaggedDate: cls.discard_tags,

            _datatag._AnsibleTaggedTime: cls.discard_tags,

            _datatag._AnsibleTaggedDateTime: cls.discard_tags,

            _datatag._AnsibleTaggedStr: cls.discard_tags,

            _datatag._AnsibleTaggedInt: cls.discard_tags,

            _datatag._AnsibleTaggedFloat: cls.discard_tags,

            _datatag._AnsibleTaggedSet: cls.discard_tags,

            _datatag._AnsibleTaggedList: cls.discard_tags,

            _datatag._AnsibleTaggedTuple: cls.discard_tags,

            _datatag._AnsibleTaggedDict: cls.discard_tags,

        }



        cls.deserialize_map = {

            '__ansible_unsafe': _functools.partial(cls.unsupported_target_type_error, '__ansible_unsafe'),

            '__ansible_vault': _functools.partial(cls.unsupported_target_type_error, '__ansible_vault'),

        }



        cls.handle_key = cls._handle_key_str_fallback                                                                        





class Encoder(_profiles.AnsibleProfileJSONEncoder):

    _profile = _Profile





class Decoder(_profiles.AnsibleProfileJSONDecoder):

    _profile = _Profile

