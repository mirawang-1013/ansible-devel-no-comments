



from __future__ import annotations



from ansible.module_utils._internal import _traceback

from ansible.module_utils.common import warnings



import pytest





class ModuleEnvMocker:

    



    def __init__(self, mp: pytest.MonkeyPatch):

        self._mp = mp

        self.reset_warnings()

        self.reset_deprecations()

        self.set_traceback_config()



    def set_traceback_config(self, value: list[_traceback.TracebackEvent] | None = None) -> None:

        

        self._mp.setattr(_traceback, '_module_tracebacks_enabled_events', value or [])



    def reset_warnings(self) -> None:

        

        self._mp.setattr(warnings, '_global_warnings', {})



    def reset_deprecations(self) -> None:

        

        self._mp.setattr(warnings, '_global_deprecations', {})





@pytest.fixture

def module_env_mocker(monkeypatch: pytest.MonkeyPatch) -> ModuleEnvMocker:

    

    return ModuleEnvMocker(monkeypatch)

