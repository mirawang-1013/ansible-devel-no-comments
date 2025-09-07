                                             

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

from __future__ import annotations



import typing as t



from ansible._internal._templating import _jinja_bits

from ansible.errors import AnsibleTemplateError

from ansible.module_utils.common.validation import _check_type_list_strict

from ansible.plugins.action import ActionBase

from ansible._internal._templating._engine import TemplateEngine





class ActionModule(ActionBase):

    



    _requires_connection = False



    @classmethod

    def finalize_task_arg(cls, name: str, value: t.Any, templar: TemplateEngine, context: t.Any) -> t.Any:

        if name != 'that':

                                                                                                    

            return super().finalize_task_arg(name, value, templar, context)



        if not isinstance(value, str):

                                                                                                                                            

            return value



                                                                                                                                       

        if _jinja_bits.is_possibly_all_template(value):

            try:

                templated_that = templar.resolve_to_container(value)

            except AnsibleTemplateError:

                pass

            else:

                if isinstance(templated_that, list):                                             

                    return templated_that



        return value



    def run(self, tmp=None, task_vars=None):

        if task_vars is None:

            task_vars = dict()



        result = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



        validation_result, new_module_args = self.validate_argument_spec(

            argument_spec=dict(

                fail_msg=dict(type=str_or_list_of_str, aliases=['msg'], default='Assertion failed'),

                success_msg=dict(type=str_or_list_of_str, default='All assertions passed'),

                quiet=dict(type='bool', default=False),

                                                                                                          

                that=dict(type=_check_type_list_strict, required=True),

            ),

        )



        fail_msg = new_module_args['fail_msg']

        success_msg = new_module_args['success_msg']

        quiet = new_module_args['quiet']

        that_list = new_module_args['that']



        if not quiet:

            result['_ansible_verbose_always'] = True



        for that in that_list:

            test_result = self._templar.evaluate_conditional(conditional=that)

            if not test_result:

                result['failed'] = True

                result['evaluated_to'] = test_result

                result['assertion'] = that



                result['msg'] = fail_msg



                return result



        result['changed'] = False

        result['msg'] = success_msg

        return result





def str_or_list_of_str(value: t.Any) -> str | list[str]:

    if isinstance(value, str):

        return value



    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):

        raise TypeError("a string or list of strings is required")



    return value

