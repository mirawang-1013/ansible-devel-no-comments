



from __future__ import annotations



import os



from ....util import (

    display,

    generate_password,

)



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



KRB5_PASSWORD_ENV = 'KRB5_PASSWORD'





class HttptesterProvider(CloudProvider):

    



    def __init__(self, args: IntegrationConfig) -> None:

        super().__init__(args)



        self.image = os.environ.get('ANSIBLE_HTTP_TEST_CONTAINER', 'quay.io/ansible/http-test-container:3.3.0')



        self.uses_docker = True



    def setup(self) -> None:

        

        super().setup()



        ports = [

            80,

            88,

            443,

            444,

            749,

        ]



        aliases = [

            'ansible.http.tests',

            'sni1.ansible.http.tests',

            'fail.ansible.http.tests',

            'self-signed.ansible.http.tests',

        ]



        descriptor = run_support_container(

            self.args,

            self.platform,

            self.image,

            'http-test-container',

            ports,

            aliases=aliases,

            env={

                KRB5_PASSWORD_ENV: generate_password(),

            },

        )



        if not descriptor:

            return



                                                           

                                                                           

                                                                                             

        krb5_password = descriptor.details.container.env_dict()[KRB5_PASSWORD_ENV]

        display.sensitive.add(krb5_password)



        self._set_cloud_config(KRB5_PASSWORD_ENV, krb5_password)





class HttptesterEnvironment(CloudEnvironment):

    



    def get_environment_config(self) -> CloudEnvironmentConfig:

        

        return CloudEnvironmentConfig(

            env_vars=dict(

                HTTPTESTER='1',                                                                                  

                KRB5_PASSWORD=str(self._get_cloud_config(KRB5_PASSWORD_ENV)),

            )

        )

