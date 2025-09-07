                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import unittest

from ansible.errors import AnsibleParserError

from ansible.playbook import Playbook

from ansible.vars.manager import VariableManager



from units.mock.loader import DictDataLoader





class TestPlaybook(unittest.TestCase):



    def test_empty_playbook(self):

        fake_loader = DictDataLoader({})

        p = Playbook(loader=fake_loader)



    def test_basic_playbook(self):

        fake_loader = DictDataLoader({

            "test_file.yml": """
            - hosts: all
            """,

        })

        p = Playbook.load("test_file.yml", loader=fake_loader)

        plays = p.get_plays()



    def test_bad_playbook_files(self):

        fake_loader = DictDataLoader({

                                                                

            "bad_list.yml": """
            foo: bar

            """,

                                                                       

            "bad_entry.yml": """
            -
              - "This should be a mapping..."

            """,

        })

        vm = VariableManager()

        self.assertRaises(AnsibleParserError, Playbook.load, "bad_list.yml", vm, fake_loader)

        self.assertRaises(AnsibleParserError, Playbook.load, "bad_entry.yml", vm, fake_loader)

