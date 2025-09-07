                                           

                      

 

                                                                    

                                                                             

 

                                                                               

                                                    

 

                                                                             

                                                                             

                                                          

 

                                                                             

                                                                           

                                                                            

                                                                           

                                                                     

                                                                      

                                                                          

                                                                         

                                                                         

                                                                            

                             



                                                                                        



                

                                                                                        



from __future__ import annotations



                                                                            

_BUNDLED_METADATA = {"pypi_name": "wrapt", "version": "1.17.2"}



import sys

import operator

import inspect



PY2 = sys.version_info[0] == 2



if PY2:

    string_types = basestring,

else:

    string_types = str,



def with_metaclass(meta, *bases):

    

    return meta("NewBase", bases, {})



class _ObjectProxyMethods(object):



                                                                

                                                                

                                                                   

                                                                       

                                                                     

                                                                     

                                                                   

                 



    @property

    def __module__(self):

        return self.__wrapped__.__module__



    @__module__.setter

    def __module__(self, value):

        self.__wrapped__.__module__ = value



    @property

    def __doc__(self):

        return self.__wrapped__.__doc__



    @__doc__.setter

    def __doc__(self, value):

        self.__wrapped__.__doc__ = value



                                                                    

                                                       



    @property

    def __dict__(self):

        return self.__wrapped__.__dict__



                                                                       

                                                                       

                                                                    

                                                               



    @property

    def __weakref__(self):

        return self.__wrapped__.__weakref__



class _ObjectProxyMetaType(type):

    def __new__(cls, name, bases, dictionary):

                                                                 

                                                                       

                                                                 

                                                                         



        dictionary.update(vars(_ObjectProxyMethods))



        return type.__new__(cls, name, bases, dictionary)



class ObjectProxy(with_metaclass(_ObjectProxyMetaType)):



    __slots__ = '__wrapped__'



    def __init__(self, wrapped):

        object.__setattr__(self, '__wrapped__', wrapped)



                                                                     

                                                                        

                                             



        try:

            object.__setattr__(self, '__qualname__', wrapped.__qualname__)

        except AttributeError:

            pass



                                                                         

                                                                 



        try:

            object.__setattr__(self, '__annotations__', wrapped.__annotations__)

        except AttributeError:

            pass



    def __self_setattr__(self, name, value):

        object.__setattr__(self, name, value)



    @property

    def __name__(self):

        return self.__wrapped__.__name__



    @__name__.setter

    def __name__(self, value):

        self.__wrapped__.__name__ = value



    @property

    def __class__(self):

        return self.__wrapped__.__class__



    @__class__.setter

    def __class__(self, value):

        self.__wrapped__.__class__ = value



    def __dir__(self):

        return dir(self.__wrapped__)



    def __str__(self):

        return str(self.__wrapped__)



    if not PY2:

        def __bytes__(self):

            return bytes(self.__wrapped__)



    def __repr__(self):

        return '<{} at 0x{:x} for {} at 0x{:x}>'.format(

                type(self).__name__, id(self),

                type(self.__wrapped__).__name__,

                id(self.__wrapped__))



    def __format__(self, format_spec):

        return format(self.__wrapped__, format_spec)



    def __reversed__(self):

        return reversed(self.__wrapped__)



    if not PY2:

        def __round__(self, ndigits=None):

            return round(self.__wrapped__, ndigits)



    if sys.hexversion >= 0x03070000:

        def __mro_entries__(self, bases):

            return (self.__wrapped__,)



    def __lt__(self, other):

        return self.__wrapped__ < other



    def __le__(self, other):

        return self.__wrapped__ <= other



    def __eq__(self, other):

        return self.__wrapped__ == other



    def __ne__(self, other):

        return self.__wrapped__ != other



    def __gt__(self, other):

        return self.__wrapped__ > other



    def __ge__(self, other):

        return self.__wrapped__ >= other



    def __hash__(self):

        return hash(self.__wrapped__)



    def __nonzero__(self):

        return bool(self.__wrapped__)



    def __bool__(self):

        return bool(self.__wrapped__)



    def __setattr__(self, name, value):

        if name.startswith('_self_'):

            object.__setattr__(self, name, value)



        elif name == '__wrapped__':

            object.__setattr__(self, name, value)

            try:

                object.__delattr__(self, '__qualname__')

            except AttributeError:

                pass

            try:

                object.__setattr__(self, '__qualname__', value.__qualname__)

            except AttributeError:

                pass

            try:

                object.__delattr__(self, '__annotations__')

            except AttributeError:

                pass

            try:

                object.__setattr__(self, '__annotations__', value.__annotations__)

            except AttributeError:

                pass



        elif name == '__qualname__':

            setattr(self.__wrapped__, name, value)

            object.__setattr__(self, name, value)



        elif name == '__annotations__':

            setattr(self.__wrapped__, name, value)

            object.__setattr__(self, name, value)



        elif hasattr(type(self), name):

            object.__setattr__(self, name, value)



        else:

            setattr(self.__wrapped__, name, value)



    def __getattr__(self, name):

                                                          

                                                      



        if name == '__wrapped__':

            raise ValueError('wrapper has not been initialised')



        return getattr(self.__wrapped__, name)



    def __delattr__(self, name):

        if name.startswith('_self_'):

            object.__delattr__(self, name)



        elif name == '__wrapped__':

            raise TypeError('__wrapped__ must be an object')



        elif name == '__qualname__':

            object.__delattr__(self, name)

            delattr(self.__wrapped__, name)



        elif hasattr(type(self), name):

            object.__delattr__(self, name)



        else:

            delattr(self.__wrapped__, name)



    def __add__(self, other):

        return self.__wrapped__ + other



    def __sub__(self, other):

        return self.__wrapped__ - other



    def __mul__(self, other):

        return self.__wrapped__ * other



    def __div__(self, other):

        return operator.div(self.__wrapped__, other)



    def __truediv__(self, other):

        return operator.truediv(self.__wrapped__, other)



    def __floordiv__(self, other):

        return self.__wrapped__ // other



    def __mod__(self, other):

        return self.__wrapped__ % other



    def __divmod__(self, other):

        return divmod(self.__wrapped__, other)



    def __pow__(self, other, *args):

        return pow(self.__wrapped__, other, *args)



    def __lshift__(self, other):

        return self.__wrapped__ << other



    def __rshift__(self, other):

        return self.__wrapped__ >> other



    def __and__(self, other):

        return self.__wrapped__ & other



    def __xor__(self, other):

        return self.__wrapped__ ^ other



    def __or__(self, other):

        return self.__wrapped__ | other



    def __radd__(self, other):

        return other + self.__wrapped__



    def __rsub__(self, other):

        return other - self.__wrapped__



    def __rmul__(self, other):

        return other * self.__wrapped__



    def __rdiv__(self, other):

        return operator.div(other, self.__wrapped__)



    def __rtruediv__(self, other):

        return operator.truediv(other, self.__wrapped__)



    def __rfloordiv__(self, other):

        return other // self.__wrapped__



    def __rmod__(self, other):

        return other % self.__wrapped__



    def __rdivmod__(self, other):

        return divmod(other, self.__wrapped__)



    def __rpow__(self, other, *args):

        return pow(other, self.__wrapped__, *args)



    def __rlshift__(self, other):

        return other << self.__wrapped__



    def __rrshift__(self, other):

        return other >> self.__wrapped__



    def __rand__(self, other):

        return other & self.__wrapped__



    def __rxor__(self, other):

        return other ^ self.__wrapped__



    def __ror__(self, other):

        return other | self.__wrapped__



    def __iadd__(self, other):

        self.__wrapped__ += other

        return self



    def __isub__(self, other):

        self.__wrapped__ -= other

        return self



    def __imul__(self, other):

        self.__wrapped__ *= other

        return self



    def __idiv__(self, other):

        self.__wrapped__ = operator.idiv(self.__wrapped__, other)

        return self



    def __itruediv__(self, other):

        self.__wrapped__ = operator.itruediv(self.__wrapped__, other)

        return self



    def __ifloordiv__(self, other):

        self.__wrapped__ //= other

        return self



    def __imod__(self, other):

        self.__wrapped__ %= other

        return self



    def __ipow__(self, other):

        self.__wrapped__ **= other

        return self



    def __ilshift__(self, other):

        self.__wrapped__ <<= other

        return self



    def __irshift__(self, other):

        self.__wrapped__ >>= other

        return self



    def __iand__(self, other):

        self.__wrapped__ &= other

        return self



    def __ixor__(self, other):

        self.__wrapped__ ^= other

        return self



    def __ior__(self, other):

        self.__wrapped__ |= other

        return self



    def __neg__(self):

        return -self.__wrapped__



    def __pos__(self):

        return +self.__wrapped__



    def __abs__(self):

        return abs(self.__wrapped__)



    def __invert__(self):

        return ~self.__wrapped__



    def __int__(self):

        return int(self.__wrapped__)



    def __long__(self):

        return long(self.__wrapped__)



    def __float__(self):

        return float(self.__wrapped__)



    def __complex__(self):

        return complex(self.__wrapped__)



    def __oct__(self):

        return oct(self.__wrapped__)



    def __hex__(self):

        return hex(self.__wrapped__)



    def __index__(self):

        return operator.index(self.__wrapped__)



    def __len__(self):

        return len(self.__wrapped__)



    def __contains__(self, value):

        return value in self.__wrapped__



    def __getitem__(self, key):

        return self.__wrapped__[key]



    def __setitem__(self, key, value):

        self.__wrapped__[key] = value



    def __delitem__(self, key):

        del self.__wrapped__[key]



    def __getslice__(self, i, j):

        return self.__wrapped__[i:j]



    def __setslice__(self, i, j, value):

        self.__wrapped__[i:j] = value



    def __delslice__(self, i, j):

        del self.__wrapped__[i:j]



    def __enter__(self):

        return self.__wrapped__.__enter__()



    def __exit__(self, *args, **kwargs):

        return self.__wrapped__.__exit__(*args, **kwargs)



    def __iter__(self):

        return iter(self.__wrapped__)



    def __copy__(self):

        raise NotImplementedError('object proxy must define __copy__()')



    def __deepcopy__(self, memo):

        raise NotImplementedError('object proxy must define __deepcopy__()')



    def __reduce__(self):

        raise NotImplementedError(

                'object proxy must define __reduce__()')



    def __reduce_ex__(self, protocol):

        raise NotImplementedError(

                'object proxy must define __reduce_ex__()')



class CallableObjectProxy(ObjectProxy):



    def __call__(*args, **kwargs):

        def _unpack_self(self, *args):

            return self, args



        self, args = _unpack_self(*args)



        return self.__wrapped__(*args, **kwargs)



class PartialCallableObjectProxy(ObjectProxy):



    def __init__(*args, **kwargs):

        def _unpack_self(self, *args):

            return self, args



        self, args = _unpack_self(*args)



        if len(args) < 1:

            raise TypeError('partial type takes at least one argument')



        wrapped, args = args[0], args[1:]



        if not callable(wrapped):

            raise TypeError('the first argument must be callable')



        super(PartialCallableObjectProxy, self).__init__(wrapped)



        self._self_args = args

        self._self_kwargs = kwargs



    def __call__(*args, **kwargs):

        def _unpack_self(self, *args):

            return self, args



        self, args = _unpack_self(*args)

    

        _args = self._self_args + args



        _kwargs = dict(self._self_kwargs)

        _kwargs.update(kwargs)



        return self.__wrapped__(*_args, **_kwargs)



class _FunctionWrapperBase(ObjectProxy):



    __slots__ = ('_self_instance', '_self_wrapper', '_self_enabled',

            '_self_binding', '_self_parent', '_self_owner')



    def __init__(self, wrapped, instance, wrapper, enabled=None,

            binding='callable', parent=None, owner=None):



        super(_FunctionWrapperBase, self).__init__(wrapped)



        object.__setattr__(self, '_self_instance', instance)

        object.__setattr__(self, '_self_wrapper', wrapper)

        object.__setattr__(self, '_self_enabled', enabled)

        object.__setattr__(self, '_self_binding', binding)

        object.__setattr__(self, '_self_parent', parent)

        object.__setattr__(self, '_self_owner', owner)



    def __get__(self, instance, owner):

                                                                              

                                                                          

                                                                              

                                                                            

                                  

         

                                                                            

                                                                           

                                                                   

         

                                                                             

                                      

         

                                                                               

                                                                               

                                                             

         

                                                                              

                                                                               

                                                                               

                                                                          



        if self._self_parent is None:

                                                                             

                                                            



            if self._self_binding == 'builtin':

                return self



            if self._self_binding == "class":

                return self



            binder = getattr(self.__wrapped__, '__get__', None)



            if binder is None:

                return self



            descriptor =  binder(instance, owner)



            return self.__bound_function_wrapper__(descriptor, instance,

                    self._self_wrapper, self._self_enabled,

                    self._self_binding, self, owner)



                                                                             

                                                                        

                                                         

         

                                                                              

                                                                              

                                                                                



        if self._self_instance is None and self._self_binding in ('function', 'instancemethod', 'callable'):

            descriptor = self._self_parent.__wrapped__.__get__(

                    instance, owner)



            return self._self_parent.__bound_function_wrapper__(

                    descriptor, instance, self._self_wrapper,

                    self._self_enabled, self._self_binding,

                    self._self_parent, owner)



        return self



    def __call__(*args, **kwargs):

        def _unpack_self(self, *args):

            return self, args



        self, args = _unpack_self(*args)



                                                                       

                                                                      

                                                                      

                                                                      

                                                    



        if self._self_enabled is not None:

            if callable(self._self_enabled):

                if not self._self_enabled():

                    return self.__wrapped__(*args, **kwargs)

            elif not self._self_enabled:

                return self.__wrapped__(*args, **kwargs)



                                                                      

                                                                        

                                                                       



        if self._self_binding in ('function', 'instancemethod', 'classmethod', 'callable'):

            if self._self_instance is None:

                instance = getattr(self.__wrapped__, '__self__', None)

                if instance is not None:

                    return self._self_wrapper(self.__wrapped__, instance,

                            args, kwargs)



                                                                      

                                                                       

                                                                     

                                                                     

                                                   



        return self._self_wrapper(self.__wrapped__, self._self_instance,

                args, kwargs)



    def __set_name__(self, owner, name):

                                                               

                                                                

                                                                      

                                                                      

                                             



        if hasattr(self.__wrapped__, "__set_name__"):

            self.__wrapped__.__set_name__(owner, name)



    def __instancecheck__(self, instance):

                                                                      

                                        

        return isinstance(instance, self.__wrapped__)



    def __subclasscheck__(self, subclass):

                                                                      

                                                                    

                                                                      

                                                              

                                             



        if hasattr(subclass, "__wrapped__"):

            return issubclass(subclass.__wrapped__, self.__wrapped__)

        else:

            return issubclass(subclass, self.__wrapped__)



class BoundFunctionWrapper(_FunctionWrapperBase):



    def __call__(*args, **kwargs):

        def _unpack_self(self, *args):

            return self, args



        self, args = _unpack_self(*args)



                                                                              

                                                                         

                                                                           

                                                                        

                                   



        if self._self_enabled is not None:

            if callable(self._self_enabled):

                if not self._self_enabled():

                    return self.__wrapped__(*args, **kwargs)

            elif not self._self_enabled:

                return self.__wrapped__(*args, **kwargs)



                                                                           

                                                                         



        if self._self_binding == 'function':

            if self._self_instance is None and args:

                instance, newargs = args[0], args[1:]

                if isinstance(instance, self._self_owner):

                    wrapped = PartialCallableObjectProxy(self.__wrapped__, instance)

                    return self._self_wrapper(wrapped, instance, newargs, kwargs)



            return self._self_wrapper(self.__wrapped__, self._self_instance,

                    args, kwargs)



        elif self._self_binding == 'callable':

            if self._self_instance is None:

                                                                       

                                                                               

                                                                             

                                                                              

                                                                             

                                                  



                if not args:

                    raise TypeError('missing 1 required positional argument')



                instance, args = args[0], args[1:]

                wrapped = PartialCallableObjectProxy(self.__wrapped__, instance)

                return self._self_wrapper(wrapped, instance, args, kwargs)



            return self._self_wrapper(self.__wrapped__, self._self_instance,

                    args, kwargs)



        else:

                                                                       

                                                                         

                                                                             

                                                                         

                                                                          

                                                                           

                                                                           

                                                                          

                                                                        

                                                                          

                                                                        

                                   



            instance = getattr(self.__wrapped__, '__self__', None)



            return self._self_wrapper(self.__wrapped__, instance, args,

                    kwargs)



class FunctionWrapper(_FunctionWrapperBase):



    __bound_function_wrapper__ = BoundFunctionWrapper



    def __init__(self, wrapped, wrapper, enabled=None):

                                                                       

                                                                      

                                                                     

                                                                       

                                                                  

                                                                        

                            

         

                                                                       

         

                                                                      

                                                                     

                                                                        

                          

         

                                                                        

                                                                

                                                                        

                                                              

                                                                   

                          

         

                                                                

                                                                    

                                                                     

                                                          

         

                                                                

                                                                    

                                                                 

                                                                     

                                                               

         

                                                                     

                                                                      

                                                                

                                           

         

                                                                

                                                                       

                                                             

         

                                                                     

                                     

         

                                                                         

                                                                      

                                                                     

                                                                     

                                                                    

                                                                       

                                                            

         

                                                                  

                                                                       

                                                                        

                                                                        

                                                                        

         

                                                                      

                                                                      

                                                                      

                                                                       

                                                        

         

                                                                         

                                                                         

                                                                      

                                                                      

                                                                      

                                                                         



        binding = None



        if isinstance(wrapped, _FunctionWrapperBase):

            binding = wrapped._self_binding



        if not binding:

            if inspect.isbuiltin(wrapped):

                binding = 'builtin'



            elif inspect.isfunction(wrapped):

                binding = 'function'



            elif inspect.isclass(wrapped):

                binding = 'class'



            elif isinstance(wrapped, classmethod):

                binding = 'classmethod'



            elif isinstance(wrapped, staticmethod):

                binding = 'staticmethod'



            elif hasattr(wrapped, '__self__'):

                if inspect.isclass(wrapped.__self__):

                    binding = 'classmethod'

                elif inspect.ismethod(wrapped):

                    binding = 'instancemethod'

                else:

                    binding = 'callable'



            else:

                binding = 'callable'



        super(FunctionWrapper, self).__init__(wrapped, None, wrapper,

                enabled, binding)

