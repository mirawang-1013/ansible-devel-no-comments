



from __future__ import annotations



import configparser



from ....util import (

    display,

)



from ....config import (

    IntegrationConfig,

)



from . import (

    CloudEnvironment,

    CloudEnvironmentConfig,

    CloudProvider,

)





class VultrCloudProvider(CloudProvider):

    



    def __init__(self, args: IntegrationConfig) -> None:

        super().__init__(args)



        self.uses_config = True



    def setup(self) -> None:

        

        super().setup()



        self._use_static_config()





class VultrCloudEnvironment(CloudEnvironment):

    



    def get_environment_config(self) -> CloudEnvironmentConfig:

        

        parser = configparser.ConfigParser()

        parser.read(self.config_path)



        env_vars = dict(

            VULTR_API_KEY=parser.get('default', 'key'),

        )



        display.sensitive.add(env_vars['VULTR_API_KEY'])



        ansible_vars = dict(

            vultr_resource_prefix=self.resource_prefix,

        )



        return CloudEnvironmentConfig(

            env_vars=env_vars,

            ansible_vars=ansible_vars,

        )

