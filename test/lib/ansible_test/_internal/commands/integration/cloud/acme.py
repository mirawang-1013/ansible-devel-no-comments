



from __future__ import annotations



import os



from ....config import (

    IntegrationConfig,

)



from ....containers import (

    run_support_container,

)



from . import (

    CloudEnvironment,

    CloudEnvironmentConfig,

    CloudProvider,

)





class ACMEProvider(CloudProvider):

    



    def __init__(self, args: IntegrationConfig) -> None:

        super().__init__(args)



                                                                                                          

        if os.environ.get('ANSIBLE_ACME_CONTAINER'):

            self.image = os.environ.get('ANSIBLE_ACME_CONTAINER')

        else:

            self.image = 'quay.io/ansible/acme-test-container:2.3.0'



        self.uses_docker = True



    def setup(self) -> None:

        

        super().setup()



        if self._use_static_config():

            self._setup_static()

        else:

            self._setup_dynamic()



    def _setup_dynamic(self) -> None:

        

        ports = [

            5000,                                           

            14000,                  

        ]



        descriptor = run_support_container(

            self.args,

            self.platform,

            self.image,

            'acme-simulator',

            ports,

        )



        if not descriptor:

            return



        self._set_cloud_config('acme_host', descriptor.name)



    def _setup_static(self) -> None:

        raise NotImplementedError()





class ACMEEnvironment(CloudEnvironment):

    



    def get_environment_config(self) -> CloudEnvironmentConfig:

        

        ansible_vars = dict(

            acme_host=self._get_cloud_config('acme_host'),

        )



        return CloudEnvironmentConfig(

            ansible_vars=ansible_vars,

        )

