



from __future__ import annotations as _annotations



import datetime as _datetime



from ... import _datatag

from .. import _profiles





class _Profile(_profiles._JSONSerializationProfile["Encoder", "Decoder"]):

    encode_strings_as_utf8 = True



    @classmethod

    def post_init(cls) -> None:

        cls.allowed_ansible_serializable_types = _profiles._common_module_types | _profiles._common_module_response_types



        cls.serialize_map = {

                                                                                                                                          

            set: cls.serialize_as_list,                                         

            tuple: cls.serialize_as_list,                                 

            _datetime.date: _datatag.AnsibleSerializableDate,

            _datetime.time: _datatag.AnsibleSerializableTime,

            _datetime.datetime: _datatag.AnsibleSerializableDateTime,

        }





class Encoder(_profiles.AnsibleProfileJSONEncoder):

    _profile = _Profile





class Decoder(_profiles.AnsibleProfileJSONDecoder):

    _profile = _Profile

