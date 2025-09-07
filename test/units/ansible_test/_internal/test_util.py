from __future__ import annotations



import pytest





def test_failed_non_interactive_captured_command() -> None:

    

    from ansible_test._internal.util import raw_command, SubprocessError



    with pytest.raises(SubprocessError, match='Command "ls /dev/null /does/not/exist" returned exit status [0-9]+.\n>>> Standard Error\n') as error:

        raw_command(['ls', '/dev/null', '/does/not/exist'], True)



    assert '/dev/null' in error.value.stdout

    assert '/does/not/exist' in error.value.stderr





def test_failed_non_interactive_command() -> None:

    

    from ansible_test._internal.util import raw_command, SubprocessError



    with pytest.raises(SubprocessError, match='Command "ls /dev/null /does/not/exist" returned exit status [0-9]+.') as error:

        raw_command(['ls', '/dev/null', '/does/not/exist'], False)



    assert error.value.stdout == ''

    assert error.value.stderr == ''





def test_failed_interactive_command() -> None:

    

    from ansible_test._internal.util import raw_command, SubprocessError



    with pytest.raises(SubprocessError, match='Command "ls /dev/null /does/not/exist" returned exit status [0-9]+.') as error:

        raw_command(['ls', '/dev/null', '/does/not/exist'], False, interactive=True)



    assert error.value.stdout is None

    assert error.value.stderr is None





@pytest.mark.parametrize("args,filters,expected", (

    (

                                                                        

        ['--color', '--docker', 'default', 'ping', 'split'],

        {'--docker': 1},

        ['--color', '--', 'ping', 'split'],

    ),

    (

                                         

        ['--', '--color'],

        {'--color': 1},

        ['--', '--color'],

    ),

    (

                                                                                                                  

        ['--color', '--docker', 'default', 'ping', '--', 'split'],

        {'--docker': 1},

        ['--color', '--', 'ping', 'split'],

    ),

    (

                                                  

        ['ping', '--docker', 'default', '-v'],

        {'--docker': 1},

        ['ping', '-v'],

    ),

    (

                    

        ['ping', 'split'],

        {'--docker': 1},

        ['ping', 'split'],

    ),

    (

                      

        ['--color', '--docker', 'default', '-v'],

        {'--docker': 1},

        ['--color', '-v'],

    )

))

def test_filter_args(args: list[str], filters: dict[str, int], expected: list[str]) -> None:

    

    from ansible_test._internal.util import filter_args



    assert filter_args(args, filters) == expected

