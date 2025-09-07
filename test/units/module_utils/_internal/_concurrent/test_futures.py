from __future__ import annotations



import concurrent.futures as _cf

import subprocess

import sys

import time



import pytest



from ansible.module_utils._internal._concurrent import _futures





def test_daemon_thread_pool_nonblocking_cm_exit() -> None:

    

    with _futures.DaemonThreadPoolExecutor(max_workers=1) as executor:

        future = executor.submit(time.sleep, 5)



        with pytest.raises(_cf.TimeoutError):                                                                                          

            future.result(timeout=1)



    assert future.running()                                                                                  





_task_success_msg = "work completed"

_process_success_msg = "exit success"

_timeout_sec = 3

_sleep_time_sec = _timeout_sec * 2





def test_blocking_shutdown() -> None:

    

    with pytest.raises(subprocess.TimeoutExpired):

        subprocess.run(args=[sys.executable, __file__, 'block'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True, timeout=_timeout_sec)





def test_non_blocking_shutdown() -> None:

    

    cp = subprocess.run(args=[sys.executable, __file__, ''], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True, timeout=_timeout_sec)



    assert _task_success_msg in cp.stdout

    assert _process_success_msg in cp.stdout





def _run_blocking_exit_test(use_patched: bool) -> None:                   

    

    tpe_type = _futures.DaemonThreadPoolExecutor if use_patched else _cf.ThreadPoolExecutor



    with tpe_type(max_workers=2) as tp:

        fs_non_blocking = tp.submit(lambda: print(_task_success_msg))

        assert [tp.submit(time.sleep, _sleep_time_sec) for _idx in range(4)]                             

        fs_non_blocking.result(timeout=1)



    print(_process_success_msg)





def main() -> None:                   

    

    _run_blocking_exit_test(sys.argv[1] != 'block')





if __name__ == '__main__':                   

    main()

