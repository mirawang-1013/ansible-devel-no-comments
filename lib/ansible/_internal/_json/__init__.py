



                                                                    



from __future__ import annotations



import enum

import json

import typing as t



from ansible.errors import AnsibleVariableTypeError



from ansible.module_utils._internal._datatag import (

    _ANSIBLE_ALLOWED_MAPPING_VAR_TYPES,

    _ANSIBLE_ALLOWED_NON_SCALAR_COLLECTION_VAR_TYPES,

    _ANSIBLE_ALLOWED_VAR_TYPES,

    _AnsibleTaggedStr,

    AnsibleTagHelper,

)

from ansible.module_utils._internal._json._profiles import _tagless

from ansible.parsing.vault import EncryptedString

from ansible._internal._datatag._tags import Origin, TrustedAsTemplate

from ansible._internal._templating import _transform

from ansible.module_utils import _internal

from ansible.module_utils._internal import _datatag



_sentinel = object()





class HasCurrent(t.Protocol):

    



    _current: t.Any





class StateTrackingMixIn(HasCurrent):

    



    def __init__(self, *args, **kwargs) -> None:

        super().__init__(*args, **kwargs)



        self._stack: list[t.Any] = []



    def __enter__(self) -> None:

        self._stack.append(self._current)



    def __exit__(self, *_args, **_kwargs) -> None:

        self._stack.pop()



    def _get_stack(self) -> list[t.Any]:

        if not self._stack:

            return []



        return self._stack[1:] + [self._current]





class EncryptedStringBehavior(enum.Enum):

    



    PRESERVE = enum.auto()

    """Preserves the unmodified `EncryptedString` instance."""

    DECRYPT = enum.auto()

    """Replaces the value with its decrypted plaintext."""

    REDACT = enum.auto()

    """Replaces the value with a placeholder string."""

    FAIL = enum.auto()

    """Raises an `AnsibleVariableTypeError` error."""





class AnsibleVariableVisitor:

    



    def __init__(

        self,

        *,

        trusted_as_template: bool = False,

        origin: Origin | None = None,

        convert_mapping_to_dict: bool = False,

        convert_sequence_to_list: bool = False,

        convert_custom_scalars: bool = False,

        convert_to_native_values: bool = False,

        apply_transforms: bool = False,

        visit_keys: bool = False,

        encrypted_string_behavior: EncryptedStringBehavior = EncryptedStringBehavior.DECRYPT,

    ):

        super().__init__()                               



        self.trusted_as_template = trusted_as_template

        self.origin = origin

        self.convert_mapping_to_dict = convert_mapping_to_dict

        self.convert_sequence_to_list = convert_sequence_to_list

        self.convert_custom_scalars = convert_custom_scalars

        self.convert_to_native_values = convert_to_native_values

        self.apply_transforms = apply_transforms

        self.visit_keys = visit_keys

        self.encrypted_string_behavior = encrypted_string_behavior



        if apply_transforms:

            from ansible._internal._templating import _engine



            self._template_engine = _engine.TemplateEngine()

        else:

            self._template_engine = None



        self._current: t.Any = None                               



    def __enter__(self) -> t.Any:

        

        if func := getattr(super(), '__enter__', None):

            func()



    def __exit__(self, *args, **kwargs) -> t.Any:

        

        if func := getattr(super(), '__exit__', None):

            func(*args, **kwargs)



    def visit[T](self, value: T) -> T:

        

        return self._visit(None, value)



    def _early_visit(self, value, value_type) -> t.Any:

        

        if value_type in (str, _AnsibleTaggedStr):

                                          

            if self.trusted_as_template:

                result = TrustedAsTemplate().tag(value)

            else:

                result = value

        else:

            result = _sentinel



        return result



    def _visit_key(self, key: t.Any) -> t.Any:

        

        if not self.visit_keys:

            return key



        return self._visit(None, key)                                                                 



    def _visit[T](self, key: t.Any, value: T) -> T:

        

        self._current = key                               



        value_type: type = type(value)



                                                                                                     

        if value_type is EncryptedString:                                         

            match self.encrypted_string_behavior:

                case EncryptedStringBehavior.DECRYPT:

                    value = str(value)                            

                    value_type = str

                case EncryptedStringBehavior.REDACT:

                    value = "<redacted>"                            

                    value_type = str

                case EncryptedStringBehavior.FAIL:

                    raise AnsibleVariableTypeError.from_value(obj=value)

        elif self.apply_transforms and value_type in _transform._type_transform_mapping:

            value = self._template_engine.transform(value)

            value_type = type(value)



        if self.convert_to_native_values and isinstance(value, _datatag.AnsibleTaggedObject):

            value = value._native_copy()

            value_type = type(value)



        result: T



                                                                                                                              

                                                                                                                                    



        if (result := self._early_visit(value, value_type)) is not _sentinel:

            pass

                                                                                                                                               

        elif value_type in _ANSIBLE_ALLOWED_MAPPING_VAR_TYPES:                                                          

            with self:                               

                result = AnsibleTagHelper.tag_copy(value, ((self._visit_key(k), self._visit(k, v)) for k, v in value.items()), value_type=value_type)

        elif value_type in _ANSIBLE_ALLOWED_NON_SCALAR_COLLECTION_VAR_TYPES:

            with self:                               

                result = AnsibleTagHelper.tag_copy(value, (self._visit(k, v) for k, v in enumerate(t.cast(t.Iterable, value))), value_type=value_type)

        elif self.convert_mapping_to_dict and _internal.is_intermediate_mapping(value):

            with self:                               

                result = {self._visit_key(k): self._visit(k, v) for k, v in value.items()}                            

        elif self.convert_sequence_to_list and _internal.is_intermediate_iterable(value):

            with self:                               

                result = [self._visit(k, v) for k, v in enumerate(t.cast(t.Iterable, value))]                            

        elif self.convert_custom_scalars and isinstance(value, str):

            result = str(value)                            

        elif self.convert_custom_scalars and isinstance(value, float):

            result = float(value)                            

        elif self.convert_custom_scalars and isinstance(value, int) and not isinstance(value, bool):

            result = int(value)                            

        elif value_type in _ANSIBLE_ALLOWED_VAR_TYPES:

                                                                                        

            result = value

        elif self.encrypted_string_behavior is EncryptedStringBehavior.PRESERVE and isinstance(value, EncryptedString):

            result = value                            

        else:

            raise AnsibleVariableTypeError.from_value(obj=value)



        if self.origin and not Origin.is_tagged_on(result):

                                                      

            result = self.origin.tag(result)



        return result





def json_dumps_formatted(value: object) -> str:

    

    return json.dumps(value, cls=_tagless.Encoder, sort_keys=True, indent=4)

