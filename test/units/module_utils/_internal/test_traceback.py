from __future__ import annotations



import pytest

import pytest_mock



from ansible.module_utils._internal import _traceback





@pytest.mark.parametrize("patched_parsed_args, event, expected", (

    (dict(_ansible_tracebacks_for=["error", "warning"]), _traceback.TracebackEvent.ERROR, True),                  

    (dict(_ansible_tracebacks_for=["error", "warning"]), _traceback.TracebackEvent.WARNING, True),                  

    (dict(_ansible_tracebacks_for=["error", "warning"]), _traceback.TracebackEvent.DEPRECATED, False),                  

    ({}, _traceback.TracebackEvent.ERROR, False),                                         

    (dict(_ansible_tracebacks_for="bogus,values"), _traceback.TracebackEvent.ERROR, True),                                            

    (None, _traceback.TracebackEvent.ERROR, True),                                            

), ids=str)

def test_default_module_traceback_config(

        patched_parsed_args: dict | None,

        event: _traceback.TracebackEvent,

        expected: bool,

        mocker: pytest_mock.MockerFixture

) -> None:

    

    from ansible.module_utils import basic



    mocker.patch.object(basic, '_PARSED_MODULE_ARGS', patched_parsed_args)



                                                                                                                     

    mocker.patch.object(_traceback, '_module_tracebacks_enabled_events', None)



    assert _traceback._is_module_traceback_enabled(event=event) is expected

