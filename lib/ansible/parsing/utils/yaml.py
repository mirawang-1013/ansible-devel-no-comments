                                                          

                                      

                                      

                                                                                            



from __future__ import annotations



import json

import typing as t



import yaml



from ansible.errors import AnsibleJSONParserError

from ansible._internal._errors import _error_utils

from ansible.parsing.vault import VaultSecret

from ansible.parsing.yaml.loader import AnsibleLoader

from ansible._internal._yaml._errors import AnsibleYAMLParserError

from ansible._internal._datatag._tags import Origin

from ansible._internal._json._profiles import _legacy





def from_yaml(

    data: str,

    file_name: str | None = None,

    show_content: bool = True,

    vault_secrets: list[tuple[str, VaultSecret]] | None = None,                                                                                            

    json_only: bool = False,

) -> t.Any:

    

                                                                                                                                            

                                                                           



    origin = Origin.get_or_create_tag(data, file_name)



    data = origin.tag(data)



    with _error_utils.RedactAnnotatedSourceContext.when(not show_content):

        try:

                                                     

                                                                                                     

            return json.loads(data, cls=_legacy.Decoder)

        except Exception as ex:

            json_ex = ex



        if json_only:

            AnsibleJSONParserError.handle_exception(json_ex, origin=origin)



        try:

            return yaml.load(data, Loader=AnsibleLoader)                          

        except Exception as yaml_ex:

                                                                                                                                            

                                                                                                                               

            AnsibleYAMLParserError.handle_exception(yaml_ex, origin=origin)

