                                  

                                                                                            

"""GCP plugin for integration tests."""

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





class GcpCloudProvider(CloudProvider):

    



    def __init__(self, args: IntegrationConfig) -> None:

        super().__init__(args)



        self.uses_config = True



    def setup(self) -> None:

        

        super().setup()



        if not self._use_static_config():

            display.notice(

                'static configuration could not be used. are you missing a template file?'

            )





class GcpCloudEnvironment(CloudEnvironment):

    



    def get_environment_config(self) -> CloudEnvironmentConfig:

        

        parser = configparser.ConfigParser()

        parser.read(self.config_path)



        ansible_vars = dict(

            resource_prefix=self.resource_prefix,

        )



        ansible_vars.update(dict(parser.items('default')))



        return CloudEnvironmentConfig(

            ansible_vars=ansible_vars,

        )

