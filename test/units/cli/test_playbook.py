                                              

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import unittest



import pytest



from units.mock.loader import DictDataLoader



from ansible import context

from ansible.inventory.manager import InventoryManager

from ansible.vars.manager import VariableManager



from ansible.cli.playbook import PlaybookCLI





class TestPlaybookCLI(unittest.TestCase):

    def test_flush_cache(self):

        cli = PlaybookCLI(args=["ansible-playbook", "--flush-cache", "foobar.yml"])

        cli.parse()

        self.assertTrue(context.CLIARGS['flush_cache'])



        variable_manager = VariableManager()

        fake_loader = DictDataLoader({'foobar.yml': ""})

        inventory = InventoryManager(loader=fake_loader, sources='testhost,')



        variable_manager.set_host_facts('testhost', {'canary': True})

        variable_manager._fact_cache.get('testhost')



        cli._flush_cache(inventory, variable_manager)



        with pytest.raises(KeyError):

            variable_manager._fact_cache.get('testhost')

