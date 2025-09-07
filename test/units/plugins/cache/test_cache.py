                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations





import shutil

import tempfile





import unittest

from ansible.errors import AnsibleError

from ansible.plugins.cache import CachePluginAdjudicator

from ansible.plugins.cache.memory import CacheModule as MemoryCache

from ansible.plugins.loader import cache_loader



import pytest





class TestCachePluginAdjudicator(unittest.TestCase):

    def setUp(self):

                             

        self.cache = CachePluginAdjudicator()

        self.cache['cache_key'] = {'key1': 'value1', 'key2': 'value2'}

        self.cache['cache_key_2'] = {'key': 'value'}



    def test___setitem__(self):

        self.cache['new_cache_key'] = {'new_key1': ['new_value1', 'new_value2']}

        assert self.cache['new_cache_key'] == {'new_key1': ['new_value1', 'new_value2']}



    def test_inner___setitem__(self):

        self.cache['new_cache_key'] = {'new_key1': ['new_value1', 'new_value2']}

        self.cache['new_cache_key']['new_key1'][0] = 'updated_value1'

        assert self.cache['new_cache_key'] == {'new_key1': ['updated_value1', 'new_value2']}



    def test___contains__(self):

        assert 'cache_key' in self.cache

        assert 'not_cache_key' not in self.cache



    def test_get(self):

        assert self.cache.get('cache_key') == {'key1': 'value1', 'key2': 'value2'}



    def test_get_with_default(self):

        assert self.cache.get('foo', 'bar') == 'bar'



    def test_get_without_default(self):

        assert self.cache.get('foo') is None



    def test___getitem__(self):

        with pytest.raises(KeyError):

            self.cache['foo']                                       



    def test_pop_with_default(self):

        assert self.cache.pop('foo', 'bar') == 'bar'



    def test_pop_without_default(self):

        with pytest.raises(KeyError):

            self.cache.pop('foo')



    def test_pop(self):

        v = self.cache.pop('cache_key_2')

        assert v == {'key': 'value'}

        assert 'cache_key_2' not in self.cache



    def test_update(self):

        self.cache.update({'cache_key': {'key2': 'updatedvalue'}})

        assert self.cache['cache_key']['key2'] == 'updatedvalue'



    def test_update_cache_if_changed(self):

                                                                      

                                                                        

                                                                      

        assert len(self.cache.keys()) == 2

        assert len(self.cache._plugin.keys()) == 0

        self.cache.update_cache_if_changed()

        assert len(self.cache._plugin.keys()) == 2





class TestJsonFileCache(TestCachePluginAdjudicator):

    cache_prefix = ''



    def setUp(self):

        self.cache_dir = tempfile.mkdtemp(prefix='ansible-plugins-cache-')

        self.cache = self.get_cache(self.cache_prefix)

        self.cache['cache_key'] = {'key1': 'value1', 'key2': 'value2'}

        self.cache['cache_key_2'] = {'key': 'value'}



    def get_cache(self, prefix):

        return CachePluginAdjudicator(

            plugin_name='jsonfile', _uri=self.cache_dir,

            _prefix=prefix)



    def test_keys(self):

                                                                       

                                           

        cache_writer = self.get_cache(self.cache_prefix)

        cache_writer["no_prefix"] = dict(a=1)

        cache_writer["special_test"] = dict(b=2)

        cache_writer.update_cache_if_changed()



                                                                      

        assert sorted(self.cache._plugin.keys()) == [

            'no_prefix', 'special_test']



        assert 'no_prefix' in self.cache

        assert 'special_test' in self.cache

        assert 'test' not in self.cache

        assert self.cache['no_prefix'] == dict(a=1)

        assert self.cache['special_test'] == dict(b=2)



    def tearDown(self):

        shutil.rmtree(self.cache_dir)





class TestJsonFileCachePrefix(TestJsonFileCache):

    cache_prefix = 'special_'



    def test_keys(self):

                                                                       

                                                              

        cache_writer = self.get_cache('')

        cache_writer["no_prefix"] = dict(a=1)

        cache_writer.update_cache_if_changed()



        cache_writer = self.get_cache(self.cache_prefix)

        cache_writer["test"] = dict(b=2)

        cache_writer.update_cache_if_changed()



                                                                      

        assert sorted(self.cache._plugin.keys()) == ['test']



        assert 'no_prefix' not in self.cache

        assert 'special_test' not in self.cache

        assert 'test' in self.cache

        assert self.cache['test'] == dict(b=2)





class TestCachePlugin(unittest.TestCase):

    def setUp(self):

        self.cache = cache_loader.get('memory')



    @pytest.mark.usefixtures('collection_loader')

    def test_plugin_load_failure(self):

                                                             

                                                               

        with pytest.raises(AnsibleError, match="Unable to load the cache plugin.*json.*"):

            cache_loader.get('json')



    def test_update(self):

        self.cache.set('cache_key', {'key2': 'updatedvalue'})

        assert self.cache.get('cache_key')['key2'] == 'updatedvalue'





def test_memory_cachemodule_with_loader():

    assert isinstance(cache_loader.get('memory'), MemoryCache)

