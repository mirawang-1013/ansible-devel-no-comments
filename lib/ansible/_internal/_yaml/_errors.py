from __future__ import annotations



import re



import typing as t



from yaml import MarkedYAMLError

from yaml.constructor import ConstructorError



from ansible._internal._errors import _error_utils

from ansible.errors import AnsibleParserError

from ansible._internal._datatag._tags import Origin





class AnsibleConstructorError(ConstructorError):

    





class AnsibleYAMLParserError(AnsibleParserError):

    



    _default_message = 'YAML parsing failed.'



    _include_cause_message = False                                                                                    



    _formatted_source_context_value: str | None = None



    @property

    def _formatted_source_context(self) -> str | None:

        return self._formatted_source_context_value



    @classmethod

    def handle_exception(cls, exception: Exception, origin: Origin) -> t.NoReturn:

        if isinstance(exception, MarkedYAMLError):

            origin = origin.replace(line_num=exception.problem_mark.line + 1, col_num=exception.problem_mark.column + 1)



        source_context = _error_utils.SourceContext.from_origin(origin)



        target_line = source_context.target_line or ''                                                                               



        message: str | None = None

        help_text = None



                                                                                                                                       

                                                                                                                                              

                                                                                                                                             

                                                                                                                                                   

                                                                                                                                                     

                                                                                                                                                      

                                                                       

                                                                                                                                            

         

                                                                                                                     

                                                                                                       

         

                                                                                                                                                            



                                             

        if not isinstance(exception, MarkedYAMLError):

            pass                                                                 



        elif isinstance(exception, AnsibleConstructorError):

            pass                                                                              



                         

                                                                                        

                                                                                                                                               

        elif (tab_idx := target_line.find('\t')) >= 0:

            source_context = _error_utils.SourceContext.from_origin(origin.replace(col_num=tab_idx + 1))

            message = "Tabs are usually invalid in YAML."



                                       

        elif match := re.search(r'^\s*(?:-\s+)*(?:[\w\s]+:\s+)?(?P<value>\{\{.*}})', target_line):

            source_context = _error_utils.SourceContext.from_origin(origin.replace(col_num=match.start('value') + 1))

            message = 'This may be an issue with missing quotes around a template block.'

                                                                            

            help_text = """
For example:

    raw: {{ some_var }}

Should be:

    raw: "{{ some_var }}"
"""



                                                   

        elif (

                                                                    

            not target_line.lstrip().startswith(':')

                                                     

            and (value_match := re.search(r'^\s*(?:-\s+)*(?:[\w\s\[\]{}]+:\s+)?(?P<value>.*)$', target_line))

                                           

            and (target_fragment := _replace_quoted_value(value_match.group('value')))

                                                     

            and (colon_match := re.search(r':($| )', target_fragment))

        ):

            source_context = _error_utils.SourceContext.from_origin(origin.replace(col_num=value_match.start('value') + colon_match.start() + 1))

            message = 'Colons in unquoted values must be followed by a non-space character.'

                                                                            

            help_text = """
For example:

    raw: echo 'name: ansible'

Should be:

    raw: "echo 'name: ansible'"
"""



                                            

        elif match := re.search(r'^\s*(?:-\s+)*(?:[\w\s]+:\s+)?(?P<value>[\"\'].*?\s*)$', target_line):

            suspected_value = match.group('value')

            first, last = suspected_value[0], suspected_value[-1]



            if first != last:                

                source_context = _error_utils.SourceContext.from_origin(origin.replace(col_num=match.start('value') + 1))

                message = 'Values starting with a quote must end with the same quote.'

                                                                                                                                       

                help_text = """
For example:

    raw: "foo" in bar

Should be:

    raw: '"foo" in bar'
"""

            elif first == last and target_line.count(first) > 2:                   

                source_context = _error_utils.SourceContext.from_origin(origin.replace(col_num=match.start('value') + 1))

                message = 'Values starting with a quote must end with the same quote, and not contain that quote.'

                                                                                                                                       

                help_text = """
For example:

    raw: "foo" in "bar"

Should be:

    raw: '"foo" in "bar"'
"""



        if not message:

            if isinstance(exception, MarkedYAMLError):

                                                                                          

                message = ' '.join(filter(None, (exception.context, exception.problem, exception.note)))

                message = message.strip()

                message = f'{message[0].upper()}{message[1:]}'



                if not message.endswith('.'):

                    message += '.'

            else:

                                                                                                                   

                message = str(exception)



            message = re.sub(r'\s+', ' ', message).strip()



        error = cls(message, obj=source_context.origin)

        error._formatted_source_context_value = str(source_context)

        error._help_text = help_text



        raise error from exception





def _replace_quoted_value(value: str, replacement='.') -> str:

    return re.sub(r"""^\s*('[^']*'|"[^"]*")\s*$""", lambda match: replacement * len(match.group(0)), value)

