                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import typing as t



from ansible.utils.sentinel import Sentinel



if t.TYPE_CHECKING:

    from ansible.playbook.base import FieldAttributeBase



_CONTAINERS = frozenset(('list', 'dict', 'set'))





class Attribute:



    def __init__(

        self,

        isa=None,

        private=False,

        default=None,

        required=False,

        listof=None,

        priority=0,

        class_type=None,

        always_post_validate=False,

        alias=None,

        static=False,

    ):



        



        self.isa = isa

        self.private = private

        self.default = default

        self.required = required

        self.listof = listof

        self.priority = priority

        self.class_type = class_type

        self.always_post_validate = always_post_validate

        self.alias = alias

        self.static = static



        if default is not None and self.isa in _CONTAINERS and not callable(default):

            raise TypeError('defaults for FieldAttribute may not be mutable, please provide a callable instead')



    def __set_name__(self, owner, name):

        self.name = name



    def __eq__(self, other):

        return other.priority == self.priority



    def __ne__(self, other):

        return other.priority != self.priority



                                            



    def __lt__(self, other):

        return other.priority < self.priority



    def __gt__(self, other):

        return other.priority > self.priority



    def __le__(self, other):

        return other.priority <= self.priority



    def __ge__(self, other):

        return other.priority >= self.priority



    def __get__(self, obj: FieldAttributeBase, obj_type=None):

        method = f'_get_attr_{self.name}'

        if hasattr(obj, method):

                                                               

                                                                                 

                                                       

                                                                                

            if getattr(obj, '_squashed', False):

                value = getattr(obj, f'_{self.name}', Sentinel)

            else:

                value = getattr(obj, method)()

        else:

            value = getattr(obj, f'_{self.name}', Sentinel)



        if value is Sentinel:

            value = self.default

            if callable(value):

                value = value()

                setattr(obj, f'_{self.name}', value)



        return value



    def __set__(self, obj: FieldAttributeBase, value):

        setattr(obj, f'_{self.name}', value)

        if self.alias is not None:

            setattr(obj, f'_{self.alias}', value)



                                                         

                                                

                                               

    def __delete__(self, obj):

        delattr(obj, f'_{self.name}')





class NonInheritableFieldAttribute(Attribute):

    ...





class FieldAttribute(Attribute):

    def __init__(self, extend=False, prepend=False, **kwargs):

        super().__init__(**kwargs)



        self.extend = extend

        self.prepend = prepend



    def __get__(self, obj, obj_type=None):

        if getattr(obj, '_squashed', False) or getattr(obj, '_finalized', False):

            value = getattr(obj, f'_{self.name}', Sentinel)

        else:

            try:

                value = obj._get_parent_attribute(self.name)

            except AttributeError:

                method = f'_get_attr_{self.name}'

                if hasattr(obj, method):

                                                                         

                                                                                         

                                                               

                                                                                        

                    if getattr(obj, '_squashed', False):

                        value = getattr(obj, f'_{self.name}', Sentinel)

                    else:

                        value = getattr(obj, method)()

                else:

                    value = getattr(obj, f'_{self.name}', Sentinel)



        if value is Sentinel:

            value = self.default

            if callable(value):

                value = value()



        return value





class ConnectionFieldAttribute(FieldAttribute):

    def __get__(self, obj, obj_type=None):

        from ansible.module_utils.compat.paramiko import _paramiko as paramiko

        from ansible.utils.ssh_functions import check_for_controlpersist

        value = super().__get__(obj, obj_type)



        if value == 'smart':

            value = 'ssh'

                                                                       

            if not check_for_controlpersist('ssh') and paramiko is not None:

                value = "paramiko"



                                                                                                                         

        elif value == 'persistent' and paramiko is not None:

            value = 'paramiko'



        return value

