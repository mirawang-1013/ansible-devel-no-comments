



from __future__ import annotations



import configparser



from ....util import (

    display,

)



from . import (

    CloudEnvironment,

    CloudEnvironmentConfig,

    CloudProvider,

)





class OpenNebulaCloudProvider(CloudProvider):

    



    def setup(self) -> None:

        

        super().setup()



        if not self._use_static_config():

            self._setup_dynamic()



        self.uses_config = True



    def _setup_dynamic(self) -> None:

        display.info('No config file provided, will run test from fixtures')



        config = self._read_config_template()

        values = dict(

            URL="http://localhost/RPC2",

            USERNAME='oneadmin',

            PASSWORD='onepass',

            FIXTURES='true',

            REPLAY='true',

        )

        config = self._populate_config_template(config, values)

        self._write_config(config)





class OpenNebulaCloudEnvironment(CloudEnvironment):

    



    def get_environment_config(self) -> CloudEnvironmentConfig:

        

        parser = configparser.ConfigParser()

        parser.read(self.config_path)



        ansible_vars = dict(

            resource_prefix=self.resource_prefix,

        )



        ansible_vars.update(dict(parser.items('default')))



        display.sensitive.add(ansible_vars.get('opennebula_password'))



        return CloudEnvironmentConfig(

            ansible_vars=ansible_vars,

        )

