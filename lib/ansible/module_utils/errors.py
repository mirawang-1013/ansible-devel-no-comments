                       

                                    

                                                                                                          



from __future__ import annotations





class AnsibleFallbackNotFound(Exception):

    





class AnsibleValidationError(Exception):

    



    def __init__(self, message):

        super(AnsibleValidationError, self).__init__(message)

        self.error_message = message

        """The error message passed in when the exception was raised."""



    @property

    def msg(self):

        

        return self.args[0]





class AnsibleValidationErrorMultiple(AnsibleValidationError):

    



    def __init__(self, errors=None):

        self.errors = errors[:] if errors else []

        """:class:`list` of :class:`AnsibleValidationError` objects"""



    def __getitem__(self, key):

        return self.errors[key]



    def __setitem__(self, key, value):

        self.errors[key] = value



    def __delitem__(self, key):

        del self.errors[key]



    @property

    def msg(self):

        

        return self.errors[0].args[0]



    @property

    def messages(self):

        

        return [err.msg for err in self.errors]



    def append(self, error):

        



        self.errors.append(error)



    def extend(self, errors):

        

        self.errors.extend(errors)





class AliasError(AnsibleValidationError):

    





class ArgumentTypeError(AnsibleValidationError):

    





class ArgumentValueError(AnsibleValidationError):

    





class DeprecationError(AnsibleValidationError):

    





class ElementError(AnsibleValidationError):

    





class MutuallyExclusiveError(AnsibleValidationError):

    





class NoLogError(AnsibleValidationError):

    





class RequiredByError(AnsibleValidationError):

    





class RequiredDefaultError(AnsibleValidationError):

    





class RequiredError(AnsibleValidationError):

    





class RequiredIfError(AnsibleValidationError):

    





class RequiredOneOfError(AnsibleValidationError):

    





class RequiredTogetherError(AnsibleValidationError):

    





class SubParameterTypeError(AnsibleValidationError):

    





class UnsupportedError(AnsibleValidationError):

    

