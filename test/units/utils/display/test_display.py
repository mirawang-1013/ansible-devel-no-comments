                       

                                    

                                                                                            



from __future__ import annotations





from ansible.utils.display import Display





def test_display_basic_message(capsys, mocker, display_resource):

                     

    mocker.patch('ansible.utils.display.logger', return_value=None)



    d = Display()

    d.display(u'Some displayed message')

    out, err = capsys.readouterr()

    assert out == 'Some displayed message\n'

    assert err == ''

