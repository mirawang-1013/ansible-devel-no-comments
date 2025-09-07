from __future__ import annotations



import io as _io



from yaml.resolver import Resolver



from ansible.module_utils._internal._datatag import AnsibleTagHelper

from ansible.module_utils.common.yaml import HAS_LIBYAML

from ansible._internal._datatag import _tags



from ._constructor import AnsibleConstructor, AnsibleInstrumentedConstructor



if HAS_LIBYAML:

    from yaml.cyaml import CParser



    class _YamlParser(CParser):

        def __init__(self, stream: str | bytes | _io.IOBase) -> None:

            if isinstance(stream, (str, bytes)):

                stream = AnsibleTagHelper.untag(stream)                                                  



            CParser.__init__(self, stream)



            self.name = getattr(stream, 'name', None)                                                                                            



else:

    from yaml.composer import Composer

    from yaml.reader import Reader

    from yaml.scanner import Scanner

    from yaml.parser import Parser



    class _YamlParser(Reader, Scanner, Parser, Composer):                          

        def __init__(self, stream: str | bytes | _io.IOBase) -> None:

            Reader.__init__(self, stream)

            Scanner.__init__(self)

            Parser.__init__(self)

            Composer.__init__(self)





class AnsibleInstrumentedLoader(_YamlParser, AnsibleInstrumentedConstructor, Resolver):

    



    def __init__(self, stream: str | bytes | _io.IOBase) -> None:

        _YamlParser.__init__(self, stream)



        AnsibleInstrumentedConstructor.__init__(

            self,

            origin=_tags.Origin.get_or_create_tag(stream, self.name),

            trusted_as_template=_tags.TrustedAsTemplate.is_tagged_on(stream),

        )



        Resolver.__init__(self)





class AnsibleLoader(_YamlParser, AnsibleConstructor, Resolver):

    



    def __init__(self, stream: str | bytes | _io.IOBase) -> None:

        _YamlParser.__init__(self, stream)



        AnsibleConstructor.__init__(

            self,

            origin=_tags.Origin.get_or_create_tag(stream, self.name),

            trusted_as_template=_tags.TrustedAsTemplate.is_tagged_on(stream),

        )



        Resolver.__init__(self)

