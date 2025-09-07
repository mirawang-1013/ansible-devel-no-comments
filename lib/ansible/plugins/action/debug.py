                                             

                                                         

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



from ansible.errors import AnsibleValueOmittedError, AnsibleError

from ansible.module_utils.common.validation import _check_type_str_no_conversion

from ansible.plugins.action import ActionBase

from ansible._internal._templating._jinja_common import UndefinedMarker, TruncationMarker

from ansible._internal._templating._utils import Omit

from ansible._internal._templating._marker_behaviors import ReplacingMarkerBehavior, RoutingMarkerBehavior

from ansible.utils.display import Display



display = Display()





class ActionModule(ActionBase):

    



    TRANSFERS_FILES = False

    _requires_connection = False



    def run(self, tmp=None, task_vars=None):

        validation_result, new_module_args = self.validate_argument_spec(

            argument_spec=dict(

                msg=dict(type='raw', default='Hello world!'),

                var=dict(type=_check_type_str_no_conversion),

                verbosity=dict(type='int', default=0),

            ),

            mutually_exclusive=(

                ('msg', 'var'),

            ),

        )



        result = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



                            

        verbosity = new_module_args['verbosity']



        replacing_behavior = ReplacingMarkerBehavior()



        var_behavior = RoutingMarkerBehavior({

            UndefinedMarker: replacing_behavior,

            TruncationMarker: replacing_behavior,

        })



        if verbosity <= self._display.verbosity:

            if raw_var_arg := new_module_args['var']:

                                                                   

                try:

                    results = self._templar._engine.extend(marker_behavior=var_behavior).evaluate_expression(raw_var_arg)

                except AnsibleValueOmittedError as ex:

                    results = repr(Omit)

                    display.warning("The result of the `var` expression could not be omitted; a placeholder was used instead.", obj=ex.obj)

                except Exception as ex:

                    raise AnsibleError('Error while resolving `var` expression.', obj=raw_var_arg) from ex



                result[raw_var_arg] = results

            else:

                result['msg'] = new_module_args['msg']



                                                                   

            result['_ansible_verbose_always'] = True



                                                                                      

            replacing_behavior.emit_warnings()



        else:

            result['skipped_reason'] = "Verbosity threshold not met."

            result['skipped'] = True



        result['failed'] = False



        return result

