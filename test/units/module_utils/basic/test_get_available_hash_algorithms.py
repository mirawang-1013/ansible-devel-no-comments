



from __future__ import annotations



from ansible.module_utils.basic import _get_available_hash_algorithms





def test_unavailable_algorithm(mocker):

    

    expected_algorithms = {'sha256', 'sha512'}                              



    mocker.patch('hashlib.algorithms_available', expected_algorithms | {'not_actually_available'})



    available_algorithms = _get_available_hash_algorithms()



    assert sorted(expected_algorithms) == sorted(available_algorithms)





def test_fips_mode(mocker):

    

    expected_algorithms = {'sha256', 'sha512'}                              



    mocker.patch('hashlib.algorithms_available', expected_algorithms | {'md5'})

    mocker.patch('hashlib.md5').side_effect = ValueError()                                              



    available_algorithms = _get_available_hash_algorithms()



    assert sorted(expected_algorithms) == sorted(available_algorithms)

