from __future__ import annotations



import copy

import pickle



import pytest

import jinja2

import jinja2.utils



from ansible._internal._templating._jinja_common import MarkerError, Marker





                                                                                          

                                                                                                     





def get_dunder_methods_to_intercept() -> list[str]:

    

    dunder_names = set(name for name in dir(jinja2.StrictUndefined) if name.startswith('__') and name.endswith('__'))



    strict_undefined_intercepted_method_names = set(

        name for name in dir(jinja2.StrictUndefined)

        if getattr(jinja2.StrictUndefined, name) is jinja2.StrictUndefined._fail_with_undefined_error and name != '_fail_with_undefined_error'

    )



                                                                                                                                            

    ignore_names = {

        '__class__',

        '__dir__',

        '__doc__',

        '__firstlineno__',

        '__getattr__',                                                                  

        '__getattribute__',

        '__getitem__',                                                                  

        '__getstate__',

        '__init__',

        '__init_subclass__',

        '__module__',

        '__new__',

        '__reduce__',

        '__reduce_ex__',

        '__setattr__',                                                                  

        '__slots__',                                             

        '__sizeof__',

        '__static_attributes__',

        '__subclasshook__',

    }



                                                                                              

    additional_method_names = {

        '__aiter__',

        '__delattr__',

        '__format__',

        '__repr__',

        '__setitem__',

    }



    assert not strict_undefined_intercepted_method_names - dunder_names                                                             

    assert not ignore_names & additional_method_names                                                                     



    return sorted(dunder_names - ignore_names | additional_method_names)





def test_jinja_undefined_shape():

    

    assert jinja2.StrictUndefined in Marker.__bases__                                                              



    required_attrs = (

        '_undefined_message',

        '_undefined_name',

        '_fail_with_undefined_error',

    )



    assert all(hasattr(jinja2.StrictUndefined, a) for a in required_attrs)



    assert isinstance(jinja2.StrictUndefined.__slots__, tuple)                                                                                                  





@pytest.mark.parametrize("name", get_dunder_methods_to_intercept())

def test_marker_methods(marker: Marker, name: str) -> None:

    

    method = getattr(marker, name)



    with pytest.raises(MarkerError) as err:

        method()



    assert err.value.source is marker





def test_getattr_attribute_error(marker: Marker) -> None:

    

    with pytest.raises(AttributeError) as err:

        getattr(marker, '__does_not_exist__')



    assert err.value.obj is marker

    assert err.value.name == '__does_not_exist__'





def test_getattr_propagation(marker: Marker) -> None:

    

    assert marker.does_not_exist is marker





def test_getitem_propagation(marker: Marker) -> None:

    

    assert marker['does_not_exist'] is marker





def test_setattr(marker: Marker) -> None:

    

    with pytest.raises(MarkerError) as err:

        marker.something = True



    assert err.value.source is marker





def test_setitem(marker: Marker) -> None:

    

    with pytest.raises(MarkerError) as err:

        marker['something'] = True



    assert err.value.source is marker





def test_slots(marker: Marker) -> None:

    

    assert isinstance(marker.__slots__, tuple)

    assert not hasattr(marker, '__dict__')





def marker_attrs(marker: Marker) -> list[str]:

    

    return [name for name in dir(marker) if name.startswith('_undefined_') or name.startswith('_marker_')]





def test_copy(marker: Marker) -> None:

    

    copied = copy.copy(marker)



    assert copied is not marker



    for attribute_name in marker_attrs(marker):

        assert getattr(copied, attribute_name) is getattr(marker, attribute_name), attribute_name





def test_deepcopy(marker: Marker) -> None:

    

    copied = copy.deepcopy(marker)



    assert copied is not marker



    for attribute_name in marker_attrs(marker):

        copied_value = getattr(copied, attribute_name)

        marker_value = getattr(marker, attribute_name)



        if attribute_name == '_undefined_exception':

                                                                                                

            assert copied_value is marker_value, attribute_name

        elif attribute_name == '_undefined_obj' and marker_value is jinja2.utils.missing:

                                                                                                                               

            assert copied_value is marker_value, attribute_name

        elif type(marker_value) in (str, type(None)):

                                                             

            assert copied_value == marker_value, attribute_name

        else:

                                                      

            assert copied_value is not marker_value, attribute_name





def test_pickle(marker: Marker) -> None:

    

    pickled = pickle.loads(pickle.dumps(marker))



    assert pickled is not marker



    for attribute_name in marker_attrs(marker):

        pickled_value = getattr(pickled, attribute_name)

        marker_value = getattr(marker, attribute_name)



        if attribute_name == '_marker_captured_exception':

                                                                                                                                                            

            pickled_value = str(pickled_value)

            marker_value = str(marker_value)



        assert pickled_value == marker_value, attribute_name

