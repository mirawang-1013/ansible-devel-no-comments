



from __future__ import annotations



import dataclasses

import datetime

import functools

import os

import signal

import time

import typing as t



from .io import (

    read_json_file,

)



from .config import (

    CommonConfig,

    TestConfig,

)



from .util import (

    display,

    TimeoutExpiredError,

)



from .thread import (

    WrappedThread,

)



from .constants import (

    TIMEOUT_PATH,

)



from .test import (

    TestTimeout,

)





@dataclasses.dataclass(frozen=True)

class TimeoutDetail:

    



    _DEADLINE_FORMAT = '%Y-%m-%dT%H:%M:%SZ'                                                                                          



    deadline: datetime.datetime

    duration: int | float           



    @property

    def remaining(self) -> datetime.timedelta:

        

        return self.deadline - datetime.datetime.now(tz=datetime.timezone.utc).replace(microsecond=0)



    def to_dict(self) -> dict[str, t.Any]:

        

        return dict(

            deadline=self.deadline.strftime(self._DEADLINE_FORMAT),

            duration=self.duration,

        )



    @staticmethod

    def from_dict(value: dict[str, t.Any]) -> TimeoutDetail:

        

        return TimeoutDetail(

            deadline=datetime.datetime.strptime(value['deadline'], TimeoutDetail._DEADLINE_FORMAT).replace(tzinfo=datetime.timezone.utc),

            duration=value['duration'],

        )



    @staticmethod

    def create(duration: int | float) -> TimeoutDetail | None:

        

        if not duration:

            return None



        if duration == int(duration):

            duration = int(duration)



        return TimeoutDetail(

            deadline=datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) + datetime.timedelta(seconds=int(duration * 60)),

            duration=duration,

        )





def get_timeout() -> TimeoutDetail | None:

    

    try:

        return TimeoutDetail.from_dict(read_json_file(TIMEOUT_PATH))

    except FileNotFoundError:

        return None





def configure_timeout(args: CommonConfig) -> None:

    

    if isinstance(args, TestConfig):

        configure_test_timeout(args)                                         





def configure_test_timeout(args: TestConfig) -> None:

    

    timeout = get_timeout()



    if not timeout:

        return



    timeout_remaining = timeout.remaining



    test_timeout = TestTimeout(timeout.duration)



    if timeout_remaining <= datetime.timedelta():

        test_timeout.write(args)



        raise TimeoutExpiredError(f'The {timeout.duration} minute test timeout expired {timeout_remaining * -1} ago at {timeout.deadline}.')



    display.info(f'The {timeout.duration} minute test timeout expires in {timeout_remaining} at {timeout.deadline}.', verbosity=1)



    def timeout_handler(_dummy1: t.Any, _dummy2: t.Any) -> None:

        

        test_timeout.write(args)



        raise TimeoutExpiredError(f'Tests aborted after exceeding the {timeout.duration} minute time limit.')



    def timeout_waiter(timeout_seconds: float) -> None:

        

        time.sleep(timeout_seconds)

        os.kill(os.getpid(), signal.SIGUSR1)



    signal.signal(signal.SIGUSR1, timeout_handler)



    instance = WrappedThread(functools.partial(timeout_waiter, timeout_remaining.total_seconds()), 'Timeout Watchdog')

    instance.daemon = True

    instance.start()

