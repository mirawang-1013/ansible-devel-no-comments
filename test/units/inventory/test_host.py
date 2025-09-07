                                                   

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



                                     



from __future__ import annotations



import unittest





from ansible.inventory.group import Group

from ansible.inventory.host import Host





class TestHost(unittest.TestCase):

    ansible_port = 22



    def setUp(self):

        self.hostA = Host('a')

        self.hostB = Host('b')



    def test_equality(self):

        self.assertEqual(self.hostA, self.hostA)

        self.assertNotEqual(self.hostA, self.hostB)

        self.assertNotEqual(self.hostA, Host('a'))



    def test_hashability(self):

                                                       

        self.assertEqual(hash(self.hostA), hash(Host('a')))



    def test_get_vars(self):

        host_vars = self.hostA.get_vars()

        self.assertIsInstance(host_vars, dict)



    def test_repr(self):

        host_repr = repr(self.hostA)

        self.assertIsInstance(host_repr, str)



    def test_add_group(self):

        group = Group('some_group')

        group_len = len(self.hostA.groups)

        self.hostA.add_group(group)

        self.assertEqual(len(self.hostA.groups), group_len + 1)



    def test_get_groups(self):

        group = Group('some_group')

        self.hostA.add_group(group)

        groups = self.hostA.get_groups()

        self.assertEqual(len(groups), 1)

        for _group in groups:

            self.assertIsInstance(_group, Group)



    def test_equals_none(self):

        other = None

        assert not (self.hostA == other)

        assert not (other == self.hostA)

        assert self.hostA != other

        assert other != self.hostA

        self.assertNotEqual(self.hostA, other)





class TestHostWithPort(TestHost):

    ansible_port = 8822



    def setUp(self):

        self.hostA = Host(name='a', port=self.ansible_port)

        self.hostB = Host(name='b', port=self.ansible_port)



    def test_get_vars_ansible_port(self):

        host_vars = self.hostA.get_vars()

        self.assertEqual(host_vars['ansible_port'], self.ansible_port)

