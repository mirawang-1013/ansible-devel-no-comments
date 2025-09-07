from __future__ import annotations



import collections.abc as _c

import dataclasses

import typing as t



from ansible._internal._errors import _error_utils

from ansible.errors import AnsibleRuntimeError

from ansible.module_utils._internal import _messages





class AnsibleCapturedError(AnsibleRuntimeError):

    



    context: t.ClassVar[str]



    def __init__(

        self,

        *,

        obj: t.Any = None,

        event: _messages.Event,

    ) -> None:

        super().__init__(

            obj=obj,

        )



        self._event = event





class AnsibleResultCapturedError(AnsibleCapturedError, _error_utils.ContributesToTaskResult):

    



    def __init__(self, event: _messages.Event, result: dict[str, t.Any]) -> None:

        super().__init__(event=event)



        self._result = result



    @property

    def result_contribution(self) -> _c.Mapping[str, object]:

        return self._result



    @classmethod

    def maybe_raise_on_result(cls, result: dict[str, t.Any]) -> None:

        

        if error_summary := cls.normalize_result_exception(result):

            raise error_summary.error_type(error_summary.event, result)



    @classmethod

    def normalize_result_exception(cls, result: dict[str, t.Any]) -> CapturedErrorSummary | None:

        

        if type(cls) is AnsibleResultCapturedError:                                         

            raise TypeError('The normalize_result_exception method cannot be called on the AnsibleCapturedError base type, use a derived type.')



        if not isinstance(result, dict):

            raise TypeError(f'Malformed result. Received {type(result)} instead of {dict}.')



        failed = result.get('failed')                                                                                                             

        exception = result.pop('exception', None)



        if not failed and not exception:

            return None



        if isinstance(exception, CapturedErrorSummary):

            error_summary = exception

        elif isinstance(exception, _messages.ErrorSummary):

            error_summary = CapturedErrorSummary(

                event=exception.event,

                error_type=cls,

            )

        else:

                                              

            error_summary = CapturedErrorSummary(

                event=_messages.Event(

                    msg=str(result.get('msg', 'Unknown error.')),

                    formatted_traceback=cls._normalize_traceback(exception),

                ),

                error_type=cls,

            )



        result.update(exception=error_summary)



        return error_summary if failed else None                                                                                           



    @classmethod

    def _normalize_traceback(cls, value: object | None) -> str | None:

        

        if not value:

            return None



        value = str(value).rstrip()



        if not value:

            return None



        return value + '\n'





class AnsibleActionCapturedError(AnsibleResultCapturedError):

    



    _default_message = 'Action failed.'

    context = 'action'





class AnsibleModuleCapturedError(AnsibleResultCapturedError):

    



    _default_message = 'Module failed.'

    context = 'target'





@dataclasses.dataclass(**_messages._dataclass_kwargs)

class CapturedErrorSummary(_messages.ErrorSummary):

    error_type: type[AnsibleResultCapturedError] | None = None

