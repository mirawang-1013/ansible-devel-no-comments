



from __future__ import annotations



import abc

import dataclasses

import datetime

import json

import pathlib

import tempfile

import typing as t



from ..config import (

    CommonConfig,

    TestConfig,

)



from ..util import (

    ApplicationError,

    display,

    get_subclasses,

    import_plugins,

    raw_command,

    cache,

)





@dataclasses.dataclass(frozen=True, kw_only=True)

class AuthContext:

    



    stage: str

    provider: str

    request_id: str





class AuthHelper:

    



    NAMESPACE: t.ClassVar = 'ci@core.ansible.com'



    def __init__(self, key_file: pathlib.Path) -> None:

        self.private_key_file = pathlib.Path(str(key_file).removesuffix('.pub'))

        self.public_key_file = pathlib.Path(f'{self.private_key_file}.pub')



    def sign_request(self, request: dict[str, object], context: AuthContext) -> None:

        

        request.update(

            stage=context.stage,

            provider=context.provider,

            request_id=context.request_id,

            timestamp=datetime.datetime.now(tz=datetime.timezone.utc).replace(microsecond=0).isoformat(),

        )



        with tempfile.TemporaryDirectory() as temp_dir:

            payload_path = pathlib.Path(temp_dir) / 'auth.json'

            payload_path.write_text(json.dumps(request, sort_keys=True))



            cmd = ['ssh-keygen', '-q', '-Y', 'sign', '-f', str(self.private_key_file), '-n', self.NAMESPACE, str(payload_path)]

            raw_command(cmd, capture=False, interactive=True)



            signature_path = pathlib.Path(f'{payload_path}.sig')

            signature = signature_path.read_text()



        request.update(signature=signature)





class GeneratingAuthHelper(AuthHelper, metaclass=abc.ABCMeta):

    



    def __init__(self) -> None:

        super().__init__(pathlib.Path('~/.ansible/test/ansible-core-ci').expanduser())



    def sign_request(self, request: dict[str, object], context: AuthContext) -> None:

        if not self.private_key_file.exists():

            self.generate_key_pair()



        super().sign_request(request, context)



    def generate_key_pair(self) -> None:

        

        self.private_key_file.parent.mkdir(parents=True, exist_ok=True)



        raw_command(['ssh-keygen', '-q', '-f', str(self.private_key_file), '-N', ''], capture=True)





class ChangeDetectionNotSupported(ApplicationError):

    





class CIProvider(metaclass=abc.ABCMeta):

    



    priority = 500



    @staticmethod

    @abc.abstractmethod

    def is_supported() -> bool:

        



    @property

    @abc.abstractmethod

    def code(self) -> str:

        



    @property

    @abc.abstractmethod

    def name(self) -> str:

        



    @abc.abstractmethod

    def generate_resource_prefix(self) -> str:

        



    @abc.abstractmethod

    def get_base_commit(self, args: CommonConfig) -> str:

        



    @abc.abstractmethod

    def detect_changes(self, args: TestConfig) -> t.Optional[list[str]]:

        



    @abc.abstractmethod

    def supports_core_ci_auth(self) -> bool:

        



    @abc.abstractmethod

    def prepare_core_ci_request(self, config: dict[str, object], context: AuthContext) -> dict[str, object]:

        



    @abc.abstractmethod

    def get_git_details(self, args: CommonConfig) -> t.Optional[dict[str, t.Any]]:

        





@cache

def get_ci_provider() -> CIProvider:

    

    provider = None



    import_plugins('ci')



    candidates = sorted(get_subclasses(CIProvider), key=lambda subclass: (subclass.priority, subclass.__name__))



    for candidate in candidates:

        if candidate.is_supported():

            provider = candidate()

            break



    if provider.code:

        display.info('Detected CI provider: %s' % provider.name)



    return provider

