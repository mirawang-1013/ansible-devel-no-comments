                                                          

                                                                                            



from __future__ import annotations



import collections.abc as _c

import enum

import types

import typing as t



from json import JSONDecodeError



from ansible.module_utils.common.text.converters import to_text

from ..module_utils.datatag import native_type_name

from ansible._internal._datatag import _tags

from .._internal._errors import _error_utils

from ansible.module_utils._internal import _text_utils



if t.TYPE_CHECKING:

    from ansible.plugins import loader as _t_loader





class ExitCode(enum.IntEnum):

    SUCCESS = 0                                      

    GENERIC_ERROR = 1                                      

    HOST_FAILED = 2                                      

    HOST_UNREACHABLE = 4                                      

    PARSER_ERROR = 4                                                       

    INVALID_CLI_OPTION = 5

    UNICODE_ERROR = 6                            

    KEYBOARD_INTERRUPT = 99

    UNKNOWN_ERROR = 250





class AnsibleError(Exception):

    



    _exit_code = ExitCode.GENERIC_ERROR

    _default_message = ''

    _default_help_text: str | None = None

    _include_cause_message = True

    """
    When `True`, the exception message will be augmented with cause message(s).
    Subclasses doing complex error analysis can disable this to take responsibility for reporting cause messages as needed.
    """



    def __init__(

        self,

        message: str = "",

        obj: t.Any = None,

        show_content: bool = True,

        suppress_extended_error: bool | types.EllipsisType = ...,

        orig_exc: BaseException | None = None,

        help_text: str | None = None,

    ) -> None:

                                                                                                           

        if message is None:

            message = ''

        elif not isinstance(message, str):

            message = str(message)



        if self._default_message and message:

            message = _text_utils.concat_message(self._default_message, message)

        elif self._default_message:

            message = self._default_message

        elif not message:

            message = f'Unexpected {type(self).__name__} error.'



        super().__init__(message)



        self._show_content = show_content

        self._message = message

        self._help_text_value = help_text or self._default_help_text

        self.obj = obj



                                                                                                                                

                                                                                   

        self.orig_exc = orig_exc



        if suppress_extended_error is not ...:

            from ..utils.display import Display



            if suppress_extended_error:

                self._show_content = False



            Display().deprecated(

                msg=f"The `suppress_extended_error` argument to `{type(self).__name__}` is deprecated.",

                version="2.23",

                help_text="Use `show_content=False` instead.",

            )



    @property

    def _original_message(self) -> str:

        return self._message



    @property

    def message(self) -> str:

        

        return _error_utils.format_exception_message(self)



    @message.setter

    def message(self, val) -> None:

        self._message = val



    @property

    def _formatted_source_context(self) -> str | None:

        with _error_utils.RedactAnnotatedSourceContext.when(not self._show_content):

            if source_context := _error_utils.SourceContext.from_value(self.obj):

                return str(source_context)



        return None



    @property

    def _help_text(self) -> str | None:

        return self._help_text_value



    @_help_text.setter

    def _help_text(self, value: str | None) -> None:

        self._help_text_value = value



    def __str__(self) -> str:

        return self.message



    def __getstate__(self) -> dict[str, t.Any]:

        

        state = t.cast(dict[str, t.Any], super().__getstate__())

        state.update(

            args=self.args,

            __cause__=self.__cause__,

            __context__=self.__context__,

            __suppress_context__=self.__suppress_context__,

        )



        return state



    def __reduce__(self) -> tuple[t.Callable, tuple[type], dict[str, t.Any]]:

        

        return type(self).__new__, (type(self),), self.__getstate__()





class AnsibleUndefinedConfigEntry(AnsibleError):

    





class AnsibleTaskError(AnsibleError):

    



    _default_message = 'Task failed.'





class AnsiblePromptInterrupt(AnsibleError):

    





class AnsiblePromptNoninteractive(AnsibleError):

    





class AnsibleAssertionError(AnsibleError, AssertionError):

    





class AnsibleOptionsError(AnsibleError):

    



                                                                    

                                                                                                                                                  

    _exit_code = ExitCode.INVALID_CLI_OPTION





class AnsibleRequiredOptionError(AnsibleOptionsError):

    





class AnsibleParserError(AnsibleError):

    



    _exit_code = ExitCode.PARSER_ERROR





class AnsibleFieldAttributeError(AnsibleParserError):

    





class AnsibleJSONParserError(AnsibleParserError):

    



    _default_message = 'JSON parsing failed.'

    _include_cause_message = False                                                                                    



    @classmethod

    def handle_exception(cls, exception: Exception, origin: _tags.Origin) -> t.NoReturn:

        if isinstance(exception, JSONDecodeError):

            origin = origin.replace(line_num=exception.lineno, col_num=exception.colno)



        message = str(exception)



        error = cls(message, obj=origin)



        raise error from exception





class AnsibleInternalError(AnsibleError):

    





class AnsibleRuntimeError(AnsibleError):

    





class AnsibleModuleError(AnsibleRuntimeError):

    





class AnsibleConnectionFailure(AnsibleRuntimeError, _error_utils.ContributesToTaskResult):

    



    @property

    def result_contribution(self) -> t.Mapping[str, object]:

        return dict(unreachable=True)



    @property

    def omit_failed_key(self) -> bool:

        return True





class AnsibleAuthenticationFailure(AnsibleConnectionFailure):

    



    _default_message = "Failed to authenticate."





class AnsibleCallbackError(AnsibleRuntimeError):

    





class AnsibleTemplateError(AnsibleRuntimeError):

    





class TemplateTrustCheckFailedError(AnsibleTemplateError):

    



    _default_message = 'Encountered untrusted template or expression.'

    _default_help_text = ('Templates and expressions must be defined by trusted sources such as playbooks or roles, '

                          'not untrusted sources such as module results.')





class AnsibleTemplateTransformLimitError(AnsibleTemplateError):

    



    _default_message = "Template transform limit exceeded."





class AnsibleTemplateSyntaxError(AnsibleTemplateError):

    





class AnsibleBrokenConditionalError(AnsibleTemplateError):

    



    _default_help_text = 'Broken conditionals can be temporarily allowed with the `ALLOW_BROKEN_CONDITIONALS` configuration option.'





class AnsibleUndefinedVariable(AnsibleTemplateError):

    





class AnsibleValueOmittedError(AnsibleTemplateError):

    



    _default_message = "A template was resolved to an Omit scalar."

    _default_help_text = "Callers must be prepared to handle this value. This is most likely a bug in the code requesting templating."





class AnsibleTemplatePluginError(AnsibleTemplateError):

    





                                                                                          

AnsibleFilterError = AnsibleTemplatePluginError

AnsibleLookupError = AnsibleTemplatePluginError





class AnsibleFileNotFound(AnsibleRuntimeError):

    



    def __init__(self, message="", obj=None, show_content=True, suppress_extended_error=..., orig_exc=None, paths=None, file_name=None):



        self.file_name = file_name

        self.paths = paths



        if message:

            message += "\n"

        if self.file_name:

            message += "Could not find or access '%s'" % to_text(self.file_name)

        else:

            message += "Could not find file"



        if self.paths and isinstance(self.paths, _c.Sequence):

            searched = to_text('\n\t'.join(self.paths))

            if message:

                message += "\n"

            message += "Searched in:\n\t%s" % searched



        message += " on the Ansible Controller.\nIf you are using a module and expect the file to exist on the remote, see the remote_src option"



        super(AnsibleFileNotFound, self).__init__(message=message, obj=obj, show_content=show_content,

                                                  suppress_extended_error=suppress_extended_error, orig_exc=orig_exc)





class AnsibleAction(AnsibleRuntimeError, _error_utils.ContributesToTaskResult):

    



    def __init__(self, message="", obj=None, show_content=True, suppress_extended_error=..., orig_exc=None, result=None):

        super().__init__(message=message, obj=obj, show_content=show_content, suppress_extended_error=suppress_extended_error, orig_exc=orig_exc)



        self._result = result or {}



    @property

    def result_contribution(self) -> _c.Mapping[str, object]:

        return self._result



    @property

    def result(self) -> dict[str, object]:

        

        return dict(self.result_contribution)





class AnsibleActionSkip(AnsibleAction):

    



    @property

    def result_contribution(self) -> _c.Mapping[str, object]:

        return self._result | dict(

            skipped=True,

            msg=self.message,

        )



    @property

    def omit_failed_key(self) -> bool:

        return True



    @property

    def omit_exception_key(self) -> bool:

        return True





class AnsibleActionFail(AnsibleAction):

    



    @property

    def result_contribution(self) -> _c.Mapping[str, object]:

        return self._result | dict(

            failed=True,

            msg=self.message,

        )





class _ActionDone(AnsibleAction):

    



    @property

    def omit_failed_key(self) -> bool:

        return not self._result.get('failed')



    @property

    def omit_exception_key(self) -> bool:

        return not self._result.get('failed')





class AnsiblePluginError(AnsibleError):

    



    def __init__(self, message: str | None = None, plugin_load_context: _t_loader.PluginLoadContext | None = None, help_text: str | None = None) -> None:

        super(AnsiblePluginError, self).__init__(message, help_text=help_text)



        self.plugin_load_context = plugin_load_context





class AnsiblePluginRemovedError(AnsiblePluginError):

    





class AnsiblePluginCircularRedirect(AnsiblePluginError):

    





class AnsibleCollectionUnsupportedVersionError(AnsiblePluginError):

    





class AnsibleTypeError(AnsibleRuntimeError, TypeError):

    





class AnsiblePluginNotFound(AnsiblePluginError):

    





class AnsibleConditionalError(AnsibleRuntimeError):

    





class AnsibleVariableTypeError(AnsibleRuntimeError):

    



    @classmethod

    def from_value(cls, *, obj: t.Any) -> t.Self:

                                                               

        type_name = type(obj).__name__ if isinstance(obj, type) else native_type_name(obj)



        return cls(message=f'Type {type_name!r} is unsupported for variable storage.', obj=obj)





def __getattr__(name: str) -> t.Any:

    

    from ..utils.display import Display



    match name:

        case 'AnsibleFilterTypeError':

            Display().deprecated(

                msg=f"Importing {name!r} is deprecated.",

                help_text=f"Import {AnsibleTypeError.__name__!r} instead.",

                version="2.23",

            )



            return AnsibleTypeError



        case '_AnsibleActionDone':

            Display().deprecated(

                msg=f"Importing {name!r} is deprecated.",

                help_text="Return directly from action plugins instead.",

                version="2.23",

            )



            return _ActionDone



    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')

