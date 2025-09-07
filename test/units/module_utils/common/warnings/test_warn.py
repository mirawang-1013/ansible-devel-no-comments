                       

                          

                                                                                            



from __future__ import annotations



import pytest

import typing as t



from ansible.module_utils._internal import _traceback, _messages

from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.common import warnings



from ansible.module_utils.common.warnings import warn

from ansible.module_utils.testing import patch_module_args

from units.mock.module import ModuleEnvMocker



pytestmark = pytest.mark.usefixtures("as_target", "module_env_mocker")





def test_warn():

    warn('Warning message')

    assert warnings.get_warning_messages() == ('Warning message',)

    assert warnings.get_warnings() == [_messages.WarningSummary(event=_messages.Event(msg='Warning message'))]





def test_warn_via_module() -> None:

    with patch_module_args():

        am = AnsibleModule(argument_spec={})



    am.warn('Warning message')



    assert warnings.get_warning_messages() == ('Warning message',)

    assert warnings.get_warnings() == [_messages.WarningSummary(event=_messages.Event(msg='Warning message'))]





def test_multiple_warnings():

    messages = [

        'First warning',

        'Second warning',

        'Third warning',

    ]



    for w in messages:

        warn(w)



    assert warnings.get_warning_messages() == tuple(messages)

    assert warnings.get_warnings() == [_messages.WarningSummary(event=_messages.Event(msg=w)) for w in messages]





def test_dedupe_with_traceback(module_env_mocker: ModuleEnvMocker) -> None:

    module_env_mocker.set_traceback_config([_traceback.TracebackEvent.WARNING])

    msg = "a warning message"



                                                                                                                                



    for _i in range(0, 10):

        warn(msg)                                                                     



    assert len(warnings.get_warning_messages()) == 1

    assert len(warnings.get_warnings()) == 1



    for _i in range(0, 10):

        warn(msg)                                                                                                         



    assert len(warnings.get_warning_messages()) == 2

    assert len(warnings.get_warnings()) == 2





@pytest.mark.parametrize(

    'test_case',

    (

        1,

        True,

        [1],

        {'k1': 'v1'},

        (1, 2),

        6.62607004,

        b'bytestr',

        None,

    )

)

def test_warn_failure(test_case: t.Any):

    with pytest.raises(TypeError, match=f"must be <class 'str'> instead of {type(test_case)}"):

        warn(test_case)

