                                              

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import unittest



from ansible.utils.shlex import shlex_split





class TestSplit(unittest.TestCase):



    def test_trivial(self):

        self.assertEqual(shlex_split("a b c"), ["a", "b", "c"])



    def test_unicode(self):

        self.assertEqual(shlex_split(u"a b \u010D"), [u"a", u"b", u"\u010D"])



    def test_quoted(self):

        self.assertEqual(shlex_split('"a b" c'), ["a b", "c"])



    def test_comments(self):

        self.assertEqual(shlex_split('"a b" c # d', comments=True), ["a b", "c"])



    def test_error(self):

        self.assertRaises(ValueError, shlex_split, 'a "b')

