from __future__ import annotations



import typing as t



import pytest



from pytest_mock import MockerFixture



from ansible._internal._errors._handler import ErrorHandler, ErrorAction

from ansible.parsing.vault import VaultSecretsContext, VaultSecret

from ansible._internal._templating._engine import _TemplateConfig

from units.mock.vault_helper import VaultTestHelper





                                                                                                                                   

                                                                                                                                       

__all__ = ['_empty_vault_secrets_context', '_ignore_untrusted_template', '_vault_secrets_context', '_zap_vault_secrets_context']





@pytest.fixture

def _zap_vault_secrets_context() -> t.Generator[None]:

    

                                                                                                                                                    

                                                                                                                        

    VaultSecretsContext._current = None



    try:

        yield

    finally:

        VaultSecretsContext._current = None





@pytest.fixture

def _empty_vault_secrets_context(_zap_vault_secrets_context) -> t.Generator[None]:

    

    VaultSecretsContext.initialize(VaultSecretsContext([]))



    yield





@pytest.fixture

def _vault_secrets_context(_zap_vault_secrets_context) -> t.Generator[VaultTestHelper]:

    

    secret = VaultSecret(b'secretbytesblah')



    VaultSecretsContext.initialize(VaultSecretsContext(secrets=[('default', secret)]))



    yield VaultTestHelper()





@pytest.fixture

def _ignore_untrusted_template(mocker: MockerFixture) -> t.Generator[None]:

    mocker.patch.object(_TemplateConfig, 'untrusted_template_handler', ErrorHandler(ErrorAction.IGNORE))



    yield

