                                                          

                                                                                            



from __future__ import annotations



import copy

import dataclasses

import enum

import typing as t

import collections.abc as c

import re



from collections import ChainMap



from ansible.errors import (

    AnsibleError,

    AnsibleValueOmittedError,

    AnsibleUndefinedVariable,

    AnsibleTemplateSyntaxError,

    AnsibleBrokenConditionalError,

    AnsibleTemplateTransformLimitError,

    TemplateTrustCheckFailedError,

)



from ansible.module_utils._internal._datatag import AnsibleTaggedObject, NotTaggableError, AnsibleTagHelper

from ansible._internal._errors._handler import Skippable

from ansible._internal._datatag._tags import Origin, TrustedAsTemplate

from ansible.utils.display import Display

from ansible.utils.vars import validate_variable_name

from ansible.parsing.dataloader import DataLoader



from ._datatag import DeprecatedAccessAuditContext

from ._jinja_bits import (

    AnsibleTemplate,

    _TemplateCompileContext,

    TemplateOverrides,

    AnsibleEnvironment,

    defer_template_error,

    create_template_error,

    is_possibly_template,

    is_possibly_all_template,

    AnsibleTemplateExpression,

    _finalize_template_result,

    FinalizeMode,

)

from ._jinja_common import _TemplateConfig, MarkerError, ExceptionMarker, JinjaCallContext

from ._lazy_containers import _AnsibleLazyTemplateMixin

from ._marker_behaviors import MarkerBehavior, FAIL_ON_UNDEFINED

from ._transform import _type_transform_mapping

from ._utils import Omit, TemplateContext, IGNORE_SCALAR_VAR_TYPES, LazyOptions

from ...module_utils.datatag import native_type_name



_display = Display()





_shared_empty_unmask_type_names: frozenset[str] = frozenset()



TRANSFORM_CHAIN_LIMIT: int = 10

"""Arbitrary limit for chained transforms to prevent cycles; an exception will be raised if exceeded."""





class TemplateMode(enum.Enum):

                                                                                          

    DEFAULT = enum.auto()

    STOP_ON_TEMPLATE = enum.auto()

    STOP_ON_CONTAINER = enum.auto()

    ALWAYS_FINALIZE = enum.auto()





@dataclasses.dataclass(kw_only=True, slots=True, frozen=True)

class TemplateOptions:

    DEFAULT: t.ClassVar[t.Self]



    value_for_omit: object = Omit

    escape_backslashes: bool = True

    preserve_trailing_newlines: bool = True

                                                                                              

                                                                                                  

    overrides: TemplateOverrides = TemplateOverrides.DEFAULT





TemplateOptions.DEFAULT = TemplateOptions()





class TemplateEncountered(Exception):

    pass





class TemplateEngine:

    



    _sentinel = object()



    def __init__(

        self,

        loader: DataLoader | None = None,

        variables: dict[str, t.Any] | ChainMap[str, t.Any] | None = None,

        variables_factory: t.Callable[[], dict[str, t.Any] | ChainMap[str, t.Any]] | None = None,

        marker_behavior: MarkerBehavior | None = None,

    ):

        self._loader = loader

        self._variables = variables

        self._variables_factory = variables_factory

        self._environment: AnsibleEnvironment | None = None



                                                                                                       

        if not marker_behavior:

            if template_ctx := TemplateContext.current(optional=True):

                marker_behavior = template_ctx.templar.marker_behavior

            else:

                marker_behavior = FAIL_ON_UNDEFINED



        self._marker_behavior = marker_behavior



    def copy(self) -> t.Self:

        new_engine = copy.copy(self)

        new_engine._environment = None



        return new_engine



    def extend(self, marker_behavior: MarkerBehavior | None = None) -> t.Self:

        new_templar = type(self)(

            loader=self._loader,

            variables=self._variables,

            variables_factory=self._variables_factory,

            marker_behavior=marker_behavior or self._marker_behavior,

        )



        if self._environment:

            new_templar._environment = self._environment



        return new_templar



    @property

    def marker_behavior(self) -> MarkerBehavior:

        return self._marker_behavior



    @property

    def basedir(self) -> str:

        

        return self._loader.get_basedir() if self._loader else '.'



    @property

    def environment(self) -> AnsibleEnvironment:

        if not self._environment:

            self._environment = AnsibleEnvironment(ansible_basedir=self.basedir)



        return self._environment



    def _create_overlay(self, template: str, overrides: TemplateOverrides) -> tuple[str, AnsibleEnvironment]:

        try:

            template, overrides = overrides._extract_template_overrides(template)

        except Exception as ex:

            raise AnsibleTemplateSyntaxError("Syntax error in template.", obj=template) from ex



        env = self.environment



        if overrides is not TemplateOverrides.DEFAULT and (overlay_kwargs := overrides.overlay_kwargs()):

            env = t.cast(AnsibleEnvironment, env.overlay(**overlay_kwargs))



        return template, env



    @staticmethod

    def _count_newlines_from_end(in_str):

        



        i = len(in_str)

        j = i - 1



        try:

            while in_str[j] == '\n':

                j -= 1

        except IndexError:

                                                                                    

            return i



        return i - 1 - j



    @property

    def available_variables(self) -> dict[str, t.Any] | ChainMap[str, t.Any]:

        

                                                                                                                               

                                                                                  

        if self._variables is None:

            self._variables = self._variables_factory() if self._variables_factory else {}



        return self._variables



    @available_variables.setter

    def available_variables(self, variables: dict[str, t.Any] | ChainMap[str, t.Any]) -> None:

        self._variables = variables



    def resolve_variable_expression(

        self,

        expression: str,

        *,

        local_variables: dict[str, t.Any] | None = None,

    ) -> t.Any:

        

        components = re.split(r'[.\[\]]', expression)



        try:

            for component in components:

                if re.fullmatch('[0-9]*', component):

                    continue                                    



                validate_variable_name(component)

        except Exception as ex:

            raise AnsibleError(f'Invalid variable expression: {expression}', obj=expression) from ex



        return self.evaluate_expression(TrustedAsTemplate().tag(expression), local_variables=local_variables)



    @staticmethod

    def variable_name_as_template(name: str) -> str:

        

        validate_variable_name(name)

        return AnsibleTagHelper.tag('{{' + name + '}}', (AnsibleTagHelper.tags(name) | {TrustedAsTemplate()}))



    def transform(self, variable: t.Any) -> t.Any:

        

        return self.template(variable, mode=TemplateMode.ALWAYS_FINALIZE, lazy_options=LazyOptions.SKIP_TEMPLATES_AND_ACCESS)



    def template(

        self,

        variable: t.Any,                                                                                                    

        *,

        options: TemplateOptions = TemplateOptions.DEFAULT,

        mode: TemplateMode = TemplateMode.DEFAULT,

        lazy_options: LazyOptions = LazyOptions.DEFAULT,

    ) -> t.Any:

        

        original_variable = variable



        for _attempt in range(TRANSFORM_CHAIN_LIMIT):

            if variable is None or (value_type := type(variable)) in IGNORE_SCALAR_VAR_TYPES:

                return variable                                                                    



            value_is_str = isinstance(variable, str)



            if template_ctx := TemplateContext.current(optional=True):

                stop_on_template = template_ctx.stop_on_template

            else:

                stop_on_template = False



            if mode is TemplateMode.STOP_ON_TEMPLATE:

                stop_on_template = True



            with (

                TemplateContext(template_value=variable, templar=self, options=options, stop_on_template=stop_on_template) as ctx,

                DeprecatedAccessAuditContext.when(ctx.is_top_level),

                JinjaCallContext(accept_lazy_markers=True),                                                                                       

            ):

                try:

                    if not value_is_str:

                                                                                              

                        if (transform := _type_transform_mapping.get(value_type)) and value_type.__name__ not in lazy_options.unmask_type_names:

                            variable = transform(variable)

                            continue



                        template_result = _AnsibleLazyTemplateMixin._try_create(variable, lazy_options)

                    elif not lazy_options.template:

                        template_result = variable

                    elif not is_possibly_template(variable, options.overrides):

                        template_result = variable

                    elif not self._trust_check(variable, skip_handler=stop_on_template):

                        template_result = variable

                    elif stop_on_template:

                        raise TemplateEncountered()

                    else:

                        compiled_template = self._compile_template(variable, options)



                        template_result = compiled_template(self.available_variables)

                        template_result = self._post_render_mutation(variable, template_result, options)

                except TemplateEncountered:

                    raise

                except Exception as ex:

                    template_result = defer_template_error(ex, variable, is_expression=False)



                if ctx.is_top_level or mode is TemplateMode.ALWAYS_FINALIZE:

                    template_result = self._finalize_top_level_template_result(

                        variable, options, template_result, stop_on_container=mode is TemplateMode.STOP_ON_CONTAINER

                    )



            return template_result



        raise AnsibleTemplateTransformLimitError(obj=original_variable)



    @staticmethod

    def _finalize_top_level_template_result(

        variable: t.Any,

        options: TemplateOptions,

        template_result: t.Any,

        is_expression: bool = False,

        stop_on_container: bool = False,

    ) -> t.Any:

        

        try:

            if template_result is Omit:

                                                                                                                                                 

                                                                                                                

                if options.value_for_omit is Omit:

                    raise AnsibleValueOmittedError()



                return options.value_for_omit                                                



            if stop_on_container and type(template_result) in AnsibleTaggedObject._collection_types:

                                                                                                      

                                                                              

                try:

                    return template_result._non_lazy_copy()

                except AttributeError:

                    return template_result                                          



            return _finalize_template_result(template_result, FinalizeMode.TOP_LEVEL)

        except TemplateEncountered:

            raise

        except Exception as ex:

            raise_from: BaseException



            if isinstance(ex, MarkerError):

                exception_to_raise = ex.source._as_exception()



                                                                                                                                                   

                                                                                                                                                   

                                                                                                                                                

                raise_from = exception_to_raise if isinstance(ex.source, ExceptionMarker) else None

            else:

                exception_to_raise = ex

                raise_from = ex



            exception_to_raise = create_template_error(exception_to_raise, variable, is_expression)



            if exception_to_raise is ex:

                raise                                                                         



            if exception_to_raise is raise_from:

                raise_from = exception_to_raise.__cause__                                                                           



            raise exception_to_raise from raise_from                                                                                            



    def _compile_template(self, template: str, options: TemplateOptions) -> t.Callable[[c.Mapping[str, t.Any]], t.Any]:

                                                                                                                 

                                                                                                                  

                                          

        try:

            stripped_template, env = self._create_overlay(template, options.overrides)



            with _TemplateCompileContext(escape_backslashes=options.escape_backslashes):

                return t.cast(AnsibleTemplate, env.from_string(stripped_template))

        except Exception as ex:

            return self._defer_jinja_compile_error(ex, template, False)



    def _compile_expression(self, expression: str, options: TemplateOptions) -> t.Callable[[c.Mapping[str, t.Any]], t.Any]:

        

        try:

            with _TemplateCompileContext(escape_backslashes=options.escape_backslashes):

                return AnsibleTemplateExpression(self.environment.compile_expression(expression, False))

        except Exception as ex:

            return self._defer_jinja_compile_error(ex, expression, True)



    def _defer_jinja_compile_error(self, ex: Exception, variable: str, is_expression: bool) -> t.Callable[[c.Mapping[str, t.Any]], t.Any]:

        deferred_error = defer_template_error(ex, variable, is_expression=is_expression)



        def deferred_exception(_jinja_vars: c.Mapping[str, t.Any]) -> t.Any:

                                                                                                                

            return self.marker_behavior.handle_marker(deferred_error)



        return deferred_exception



    def _post_render_mutation(self, template: str, result: t.Any, options: TemplateOptions) -> t.Any:

        if options.preserve_trailing_newlines and isinstance(result, str):

                                                                   

                                                            

                                                                  

                                                

             

                                                                            

                                                                 

                                                                     

                                                                

                                                             

            data_newlines = self._count_newlines_from_end(template)

            res_newlines = self._count_newlines_from_end(result)



            if data_newlines > res_newlines:

                newlines = options.overrides.newline_sequence * (data_newlines - res_newlines)

                result = AnsibleTagHelper.tag_copy(result, result + newlines)



                                                                                                                          

                                                                                                         

        if not Origin.is_tagged_on(result) and (origin := Origin.get_tag(template)):

            try:

                result = origin.tag(result)

            except NotTaggableError:

                pass                                     



        return result



    def is_template(self, data: t.Any, overrides: TemplateOverrides = TemplateOverrides.DEFAULT) -> bool:

        

        options = TemplateOptions(overrides=overrides) if overrides is not TemplateOverrides.DEFAULT else TemplateOptions.DEFAULT



        try:

            self.template(data, options=options, mode=TemplateMode.STOP_ON_TEMPLATE)

        except TemplateEncountered:

            return True

        else:

            return False



    def resolve_to_container(self, variable: t.Any, options: TemplateOptions = TemplateOptions.DEFAULT) -> t.Any:

        

        return self.template(variable, options=options, mode=TemplateMode.STOP_ON_CONTAINER)



    def evaluate_expression(

        self,

        expression: str,

        *,

        local_variables: dict[str, t.Any] | None = None,

        escape_backslashes: bool = True,

        _render_jinja_const_template: bool = False,

    ) -> t.Any:

        

        if not isinstance(expression, str):

            raise TypeError(f"Expressions must be {str!r}, got {type(expression)!r}.")



        options = TemplateOptions(escape_backslashes=escape_backslashes, preserve_trailing_newlines=False)



        with (

            TemplateContext(template_value=expression, templar=self, options=options, _render_jinja_const_template=_render_jinja_const_template) as ctx,

            DeprecatedAccessAuditContext.when(ctx.is_top_level),

        ):

            try:

                if not TrustedAsTemplate.is_tagged_on(expression):

                    raise TemplateTrustCheckFailedError(obj=expression)



                template_variables = ChainMap(local_variables, self.available_variables) if local_variables else self.available_variables

                compiled_template = self._compile_expression(expression, options)



                template_result = compiled_template(template_variables)

                template_result = self._post_render_mutation(expression, template_result, options)

            except Exception as ex:

                template_result = defer_template_error(ex, expression, is_expression=True)



            return self._finalize_top_level_template_result(expression, options, template_result, is_expression=True)



    _BROKEN_CONDITIONAL_ALLOWED_FRAGMENT = 'Broken conditionals are currently allowed because the `ALLOW_BROKEN_CONDITIONALS` configuration option is enabled.'

    _CONDITIONAL_AS_TEMPLATE_MSG = 'Conditionals should not be surrounded by templating delimiters such as {{ }} or {% %}.'



    def _strip_conditional_handle_empty(self, conditional) -> t.Any:

        

        if isinstance(conditional, str):

                                                                                                                                                              

                                                                                                                                                  

                                                                                                                  

            conditional = AnsibleTagHelper.tag_copy(conditional, conditional.strip())



        if conditional in (None, ''):

                                                                                                    

            if _TemplateConfig.allow_broken_conditionals:

                _display.deprecated(

                    msg='Empty conditional expression was evaluated as True.',

                    help_text=self._BROKEN_CONDITIONAL_ALLOWED_FRAGMENT,

                    obj=conditional,

                    version='2.23',

                )



                return True



            raise AnsibleBrokenConditionalError("Empty conditional expressions are not allowed.", obj=conditional)



        return conditional



    def _normalize_and_evaluate_conditional(self, conditional: str | bool) -> t.Any:

        

        conditional = self._strip_conditional_handle_empty(conditional)



                                                                                                               

        if type(conditional) is bool:                                         

            return conditional



        try:

            if not isinstance(conditional, str):

                if _TemplateConfig.allow_broken_conditionals:

                                                                                                                                                              

                    return self.template(conditional, mode=TemplateMode.ALWAYS_FINALIZE)



                raise AnsibleBrokenConditionalError(message="Conditional expressions must be strings.", obj=conditional)



            if is_possibly_all_template(conditional):

                                                                                                                                                

                                                                                                             

                                                                                                                                           

                                                          

                result = self.template(conditional, mode=TemplateMode.ALWAYS_FINALIZE)

                result = self._strip_conditional_handle_empty(result)



                if not isinstance(result, str):

                    _display.deprecated(msg=self._CONDITIONAL_AS_TEMPLATE_MSG, obj=conditional, version='2.23')



                    return result                     



                                                                                                            

                                                                                                    

                expression = result

            else:

                expression = conditional



                                                                                                           

                                                                                                                                           

                                                                                                                         

            return self.evaluate_expression(expression, escape_backslashes=False, _render_jinja_const_template=True)



        except AnsibleUndefinedVariable as ex:

                                                                                                                                                 

            raise AnsibleUndefinedVariable("Error while evaluating conditional.", obj=conditional) from ex



    def evaluate_conditional(self, conditional: str | bool) -> bool:

        

        result = self._normalize_and_evaluate_conditional(conditional)



        if isinstance(result, bool):

            return result



        bool_result = bool(result)



        result_origin = Origin.get_tag(result) or Origin.UNKNOWN



        msg = (

            f'Conditional result ({bool_result}) was derived from value of type {native_type_name(result)!r} at {str(result_origin)!r}. '

            'Conditionals must have a boolean result.'

        )



        if _TemplateConfig.allow_broken_conditionals:

            _display.deprecated(

                msg=msg,

                obj=conditional,

                help_text=self._BROKEN_CONDITIONAL_ALLOWED_FRAGMENT,

                version='2.23',

            )



            return bool_result



        raise AnsibleBrokenConditionalError(msg, obj=conditional)



    @staticmethod

    def _trust_check(value: str, skip_handler: bool = False) -> bool:

        

        if TrustedAsTemplate.is_tagged_on(value):

            return True



        if not skip_handler:

            with Skippable, _TemplateConfig.untrusted_template_handler.handle(TemplateTrustCheckFailedError, skip_on_ignore=True):

                raise TemplateTrustCheckFailedError(obj=value)



        return False

