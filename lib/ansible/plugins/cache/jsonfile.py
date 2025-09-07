                                         

                          

                                                                                            



from __future__ import annotations



DOCUMENTATION = """
    name: jsonfile
    short_description: JSON formatted files.
    description:
        - This cache uses JSON formatted, per host, files saved to the filesystem.
    version_added: "1.9"
    author: Ansible Core (@ansible-core)
    options:
      _uri:
        required: True
        description:
          - Path in which the cache plugin will save the JSON files
        env:
          - name: ANSIBLE_CACHE_PLUGIN_CONNECTION
        ini:
          - key: fact_caching_connection
            section: defaults
        type: path
      _prefix:
        description: User defined prefix to use when creating the JSON files
        env:
          - name: ANSIBLE_CACHE_PLUGIN_PREFIX
        ini:
          - key: fact_caching_prefix
            section: defaults
      _timeout:
        default: 86400
        description: Expiration timeout for the cache plugin data
        env:
          - name: ANSIBLE_CACHE_PLUGIN_TIMEOUT
        ini:
          - key: fact_caching_timeout
            section: defaults
        type: integer
"""



import json

import pathlib



from ansible.plugins.cache import BaseFileCacheModule





class CacheModule(BaseFileCacheModule):

    



    def _load(self, filepath: str) -> object:

        return json.loads(pathlib.Path(filepath).read_text())



    def _dump(self, value: object, filepath: str) -> None:

        pathlib.Path(filepath).write_text(json.dumps(value))

