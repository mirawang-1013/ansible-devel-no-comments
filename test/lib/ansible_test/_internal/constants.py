



from __future__ import annotations



from .._util.target.common.constants import (

    CONTROLLER_PYTHON_VERSIONS,

    REMOTE_ONLY_PYTHON_VERSIONS,

)



STATUS_HOST_CONNECTION_ERROR = 4



                                                                                                                            

                                                                                                                                                   

SOFT_RLIMIT_NOFILE = 1024



                                                             

TIMEOUT_PATH = '.ansible-test-timeout.json'



CONTROLLER_MIN_PYTHON_VERSION = CONTROLLER_PYTHON_VERSIONS[0]

SUPPORTED_PYTHON_VERSIONS = REMOTE_ONLY_PYTHON_VERSIONS + CONTROLLER_PYTHON_VERSIONS



REMOTE_PROVIDERS = [

    'default',

    'aws',

    'azure',

    'parallels',

]



SECCOMP_CHOICES = [

    'default',

    'unconfined',

]



                                                                            

                                                                                                                                       

                                                                 

                                                                                      

ANSIBLE_BIN_SYMLINK_MAP = {

    'ansible': '../lib/ansible/cli/adhoc.py',

    'ansible-config': '../lib/ansible/cli/config.py',

    'ansible-console': '../lib/ansible/cli/console.py',

    'ansible-doc': '../lib/ansible/cli/doc.py',

    'ansible-galaxy': '../lib/ansible/cli/galaxy.py',

    'ansible-inventory': '../lib/ansible/cli/inventory.py',

    'ansible-playbook': '../lib/ansible/cli/playbook.py',

    'ansible-pull': '../lib/ansible/cli/pull.py',

    'ansible-test': '../test/lib/ansible_test/_util/target/cli/ansible_test_cli_stub.py',

    'ansible-vault': '../lib/ansible/cli/vault.py',

}

