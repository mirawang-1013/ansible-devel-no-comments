from __future__ import annotations



import threading



from ansible.module_utils._internal._concurrent import _daemon_threading





def test_daemon_thread_getattr() -> None:

    

    assert _daemon_threading.current_thread is threading.current_thread





def test_daemon_threading_thread_override() -> None:

    

    assert _daemon_threading.Thread is not threading.Thread

