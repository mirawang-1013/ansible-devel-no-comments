                                                

                                                                                            



from __future__ import annotations



import typing as t



import pytest

import pytest_mock



from ansible.utils.display import Display

from ansible.utils.listify import listify_lookup_plugin_terms





@pytest.mark.parametrize("test_input, expected", (

    ([], []),

    ("foo", ["foo"]),

    (["foo"], ["foo"]),

), ids=str)

def test_listify_lookup_plugin_terms(test_input: t.Any, expected: t.Any, mocker: pytest_mock.MockerFixture) -> None:

    with mocker.patch.object(Display(), 'deprecated'):                  

        assert listify_lookup_plugin_terms(test_input) == expected



                                                                                                                                                     

                                         

                                                                                        

                         

       

