                                                  

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import unittest



from ansible._internal._datatag._tags import TrustedAsTemplate

from ansible._internal._templating._jinja_bits import AnsibleEnvironment

from ansible._internal._templating._engine import TemplateEngine





                                                                           

                                                               





class TestBackslashEscape(unittest.TestCase):



    test_data = (

                                                             

        dict(

            template=u"{{ 'test2 %s' | format('\\1') }}",

            expectation=u"test2 \\1",

            args=dict()

        ),

                                                                  

                 

        dict(

            template=u"Test 2\\3: {{ '\\1 %s' | format('\\2') }}",

            expectation=u"Test 2\\3: \\1 \\2",

            args=dict()

        ),

                                                                   

                 

        dict(

            template=u"Test 2\\3: {{ 'test2 %s' | format('\\1') }}; \\done",

            expectation=u"Test 2\\3: test2 \\1; \\done",

            args=dict()

        ),

                                                                     

        dict(

            template=u"{{ 'test2 %s' | format(var1) }}",

            expectation=u"test2 \\1",

            args=dict(var1=u'\\1')

        ),

                                                                      

                 

        dict(

            template=u"Test 2\\3: {{ var1 | format('\\2') }}",

            expectation=u"Test 2\\3: \\1 \\2",

            args=dict(var1=u'\\1 %s')

        ),

    )



    def setUp(self):

        self.env = AnsibleEnvironment()



    def test_backslash_escaping(self):



        for test in self.test_data:

            templar = TemplateEngine(None, test['args'])

            self.assertEqual(templar.template(TrustedAsTemplate().tag(test['template'])), test['expectation'])





class TestCountNewlines(unittest.TestCase):



    def test_zero_length_string(self):

        self.assertEqual(TemplateEngine._count_newlines_from_end(u''), 0)



    def test_short_string(self):

        self.assertEqual(TemplateEngine._count_newlines_from_end(u'The quick\n'), 1)



    def test_one_newline(self):

        self.assertEqual(TemplateEngine._count_newlines_from_end(u'The quick brown fox jumped over the lazy dog' * 1000 + u'\n'), 1)



    def test_multiple_newlines(self):

        self.assertEqual(TemplateEngine._count_newlines_from_end(u'The quick brown fox jumped over the lazy dog' * 1000 + u'\n\n\n'), 3)



    def test_zero_newlines(self):

        self.assertEqual(TemplateEngine._count_newlines_from_end(u'The quick brown fox jumped over the lazy dog' * 1000), 0)



    def test_all_newlines(self):

        self.assertEqual(TemplateEngine._count_newlines_from_end(u'\n' * 10), 10)



    def test_mostly_newlines(self):

        self.assertEqual(TemplateEngine._count_newlines_from_end(u'The quick brown fox jumped over the lazy dog' + u'\n' * 1000), 1000)

