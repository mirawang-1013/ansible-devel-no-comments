                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



from ansible.errors import AnsibleParserError

from ansible._internal._datatag._tags import TrustedAsTemplate

from ansible.playbook.play import Play

from ansible.playbook.task import Task

from ansible.playbook.block import Block

from ansible._internal._templating._engine import TemplateEngine



import pytest





def test_collection_static_warning(capsys):

    

    collection_name = TrustedAsTemplate().tag("foo.{{bar}}")

    p = Play.load(dict(

        name="test play",

        hosts=['foo'],

        gather_facts=False,

        connection='local',

        collections=collection_name,

    ))

    templar = TemplateEngine(None, {})

    p.post_validate(templar)

    assert collection_name in p.collections

    std_out, std_err = capsys.readouterr()

    assert '[WARNING]: "collections" is not templatable, but we found' in std_err

    assert collection_name in std_err

    assert '' == std_out





def test_collection_invalid_data_play():

    

    collection_name = {'name': 'foo'}

    with pytest.raises(AnsibleParserError):

        Play.load(dict(

            name="test play",

            hosts=['foo'],

            gather_facts=False,

            connection='local',

            collections=collection_name,

        ))





def test_collection_invalid_data_task():

    

    collection_name = {'name': 'foo'}

    with pytest.raises(AnsibleParserError):

        Task.load(dict(

            name="test task",

            collections=collection_name,

        ))





def test_collection_invalid_data_block():

    

    collection_name = {'name': 'foo'}

    with pytest.raises(AnsibleParserError):

        Block.load(dict(

            block=[dict(name="test task", collections=collection_name)]

        ))

