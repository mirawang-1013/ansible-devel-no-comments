                                                                                   



from __future__ import annotations



import pytest

import sys

import typing as t



import pytest_mock



try:

    from ansible import _internal                                                 

    from ansible.module_utils._internal import is_controller                                

    from ansible._internal._templating._jinja_common import _TemplateConfig

    from ansible._internal._errors._handler import ErrorHandler, ErrorAction

except ImportError:

                                                                                                                                                

    pass

else:

    assert _internal

    assert is_controller



                                                                                               

                                                                                                  

    _TemplateConfig.untrusted_template_handler = ErrorHandler(ErrorAction.ERROR)



    from .controller_only_conftest import *                                                          



from ansible.module_utils import _internal as _module_utils_internal

from ansible.module_utils._internal import _traceback as _module_utils_internal_traceback





def pytest_configure(config: pytest.Config):

    config.addinivalue_line("markers", "autoparam(value): metadata-driven parametrization")

    config.addinivalue_line("markers", "allow_delazify: test will delazify the result")





@pytest.fixture

def collection_loader() -> t.Iterator[None]:

    

    from ansible.utils.collection_loader._collection_finder import _AnsibleCollectionFinder



    _AnsibleCollectionFinder()._install()



    try:

        yield

    finally:

        _AnsibleCollectionFinder._remove()



        for module_to_nuke in [m for m in sys.modules if m.startswith('ansible_collections')]:

            sys.modules.pop(module_to_nuke)





                               

                                                                     

                                                                                          

                                  

                                                                 

                              

                                                                                  

 

           

 

                                  

                                                                 

                              

                                                                                 





def pytest_collection_finish(session: pytest.Session):

    

    for finder in sys.meta_path:

        if "_AnsibleCollectionFinder" in type(finder).__name__:

            assert False, "a collection loader was active after collection"





@pytest.fixture

def as_target(mocker: pytest_mock.MockerFixture) -> None:

    

    mocker.patch.object(_module_utils_internal, 'is_controller', False)

    mocker.patch.object(_module_utils_internal_traceback, '_is_traceback_enabled', _module_utils_internal_traceback._is_module_traceback_enabled)

