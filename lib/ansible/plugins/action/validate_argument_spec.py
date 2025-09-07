                        

                                                                                            



from __future__ import annotations



from ansible.errors import AnsibleError

from ansible.plugins.action import ActionBase

from ansible.module_utils.common.arg_spec import ArgumentSpecValidator

from ansible.utils.vars import combine_vars





class ActionModule(ActionBase):

    



    TRANSFERS_FILES = False

    _requires_connection = False



    def get_args_from_task_vars(self, argument_spec, task_vars):

        

        args = {}



        for argument_name, argument_attrs in argument_spec.items():

            if argument_name in task_vars:

                args[argument_name] = task_vars[argument_name]

        args = self._templar.template(args)

        return args



    def run(self, tmp=None, task_vars=None):

        

        if task_vars is None:

            task_vars = dict()



        result = super(ActionModule, self).run(tmp, task_vars)

        del tmp                                



                                                                                        

                                                                  

        result['validate_args_context'] = self._task.args.get('validate_args_context', {})



        if 'argument_spec' not in self._task.args:

            raise AnsibleError('"argument_spec" arg is required in args: %s' % self._task.args)



                                                                               

                                                            

        argument_spec_data = self._task.args.get('argument_spec')



                                                                                  

        provided_arguments = self._task.args.get('provided_arguments', {})



        if not isinstance(argument_spec_data, dict):

            raise AnsibleError('Incorrect type for argument_spec, expected dict and got %s' % type(argument_spec_data))



        if not isinstance(provided_arguments, dict):

            raise AnsibleError('Incorrect type for provided_arguments, expected dict and got %s' % type(provided_arguments))



        args_from_vars = self.get_args_from_task_vars(argument_spec_data, task_vars)

        validator = ArgumentSpecValidator(argument_spec_data)

        validation_result = validator.validate(combine_vars(args_from_vars, provided_arguments), validate_role_argument_spec=True)



        if validation_result.error_messages:

            result['failed'] = True

            result['msg'] = 'Validation of arguments failed:\n%s' % '\n'.join(validation_result.error_messages)

            result['argument_spec_data'] = argument_spec_data

            result['argument_errors'] = validation_result.error_messages

            return result



        result['changed'] = False

        result['msg'] = 'The arg spec validation passed'



        return result

