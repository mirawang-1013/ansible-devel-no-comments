



from __future__ import annotations



import abc

import dataclasses

import enum

import os

import pickle

import sys

import typing as t



from .constants import (

    SUPPORTED_PYTHON_VERSIONS,

)



from .io import (

    open_binary_file,

)



from .completion import (

    AuditMode,

    CGroupVersion,

    CompletionConfig,

    docker_completion,

    DockerCompletionConfig,

    InventoryCompletionConfig,

    network_completion,

    NetworkRemoteCompletionConfig,

    PosixCompletionConfig,

    PosixRemoteCompletionConfig,

    PosixSshCompletionConfig,

    remote_completion,

    RemoteCompletionConfig,

    windows_completion,

    WindowsRemoteCompletionConfig,

    filter_completion,

)



from .util import (

    find_python,

    get_available_python_versions,

    str_to_version,

    version_to_str,

    Architecture,

)





@dataclasses.dataclass(frozen=True)

class OriginCompletionConfig(PosixCompletionConfig):

    



    def __init__(self) -> None:

        super().__init__(name='origin')



    @property

    def supported_pythons(self) -> list[str]:

        

        current_version = version_to_str(sys.version_info[:2])

        versions = [version for version in SUPPORTED_PYTHON_VERSIONS if version == current_version] +
                   [version for version in SUPPORTED_PYTHON_VERSIONS if version != current_version]

        return versions



    def get_python_path(self, version: str) -> str:

        

        version = find_python(version)

        return version



    @property

    def is_default(self) -> bool:

        

        return False





@dataclasses.dataclass(frozen=True)

class HostContext:

    



    controller_config: t.Optional['PosixConfig']



    @property

    def controller(self) -> bool:

        

        return not self.controller_config





@dataclasses.dataclass

class HostConfig(metaclass=abc.ABCMeta):

    



    @abc.abstractmethod

    def get_defaults(self, context: HostContext) -> CompletionConfig:

        



    @abc.abstractmethod

    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        



    @property

    def is_managed(self) -> bool:

        

        return False





@dataclasses.dataclass

class PythonConfig(metaclass=abc.ABCMeta):

    



    version: t.Optional[str] = None

    path: t.Optional[str] = None



    @property

    def tuple(self) -> tuple[int, ...]:

        

        return str_to_version(self.version)



    @property

    def major_version(self) -> int:

        

        return self.tuple[0]



    def apply_defaults(self, context: HostContext, defaults: PosixCompletionConfig) -> None:

        

        if self.version in (None, 'default'):

            self.version = defaults.get_default_python(context.controller)



        if self.path:

            if self.path.endswith('/'):

                self.path = os.path.join(self.path, f'python{self.version}')



                                                                                     

        else:

            self.path = defaults.get_python_path(self.version)



    @property

    @abc.abstractmethod

    def is_managed(self) -> bool:

        





@dataclasses.dataclass

class NativePythonConfig(PythonConfig):

    



    @property

    def is_managed(self) -> bool:

        

        return False





@dataclasses.dataclass

class VirtualPythonConfig(PythonConfig):

    



    system_site_packages: t.Optional[bool] = None



    def apply_defaults(self, context: HostContext, defaults: PosixCompletionConfig) -> None:

        

        super().apply_defaults(context, defaults)



        if self.system_site_packages is None:

            self.system_site_packages = False



    @property

    def is_managed(self) -> bool:

        

        return True





@dataclasses.dataclass

class PosixConfig(HostConfig, metaclass=abc.ABCMeta):

    



    python: t.Optional[PythonConfig] = None



    @property

    @abc.abstractmethod

    def have_root(self) -> bool:

        



    @abc.abstractmethod

    def get_defaults(self, context: HostContext) -> PosixCompletionConfig:

        



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, PosixCompletionConfig)



        super().apply_defaults(context, defaults)



        self.python = self.python or NativePythonConfig()

        self.python.apply_defaults(context, defaults)





@dataclasses.dataclass

class ControllerHostConfig(PosixConfig, metaclass=abc.ABCMeta):

    



    @abc.abstractmethod

    def get_default_targets(self, context: HostContext) -> list[ControllerConfig]:

        





@dataclasses.dataclass

class RemoteConfig(HostConfig, metaclass=abc.ABCMeta):

    



    name: t.Optional[str] = None

    provider: t.Optional[str] = None

    arch: t.Optional[str] = None



    @property

    def platform(self) -> str:

        

        return self.name.partition('/')[0]



    @property

    def version(self) -> str:

        

        return self.name.partition('/')[2]



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, RemoteCompletionConfig)



        super().apply_defaults(context, defaults)



        if self.provider == 'default':

            self.provider = None



        self.provider = self.provider or defaults.provider or 'aws'

        self.arch = self.arch or defaults.arch or Architecture.X86_64



    @property

    def is_managed(self) -> bool:

        

        return True





@dataclasses.dataclass

class PosixSshConfig(PosixConfig):

    



    user: t.Optional[str] = None

    host: t.Optional[str] = None

    port: t.Optional[int] = None



    def get_defaults(self, context: HostContext) -> PosixSshCompletionConfig:

        

        return PosixSshCompletionConfig(

            user=self.user,

            host=self.host,

        )



    @property

    def have_root(self) -> bool:

        

        return self.user == 'root'





@dataclasses.dataclass

class InventoryConfig(HostConfig):

    



    path: t.Optional[str] = None



    def get_defaults(self, context: HostContext) -> InventoryCompletionConfig:

        

        return InventoryCompletionConfig()



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, InventoryCompletionConfig)





@dataclasses.dataclass

class DockerConfig(ControllerHostConfig, PosixConfig):

    



    name: t.Optional[str] = None

    image: t.Optional[str] = None

    memory: t.Optional[int] = None

    privileged: t.Optional[bool] = None

    seccomp: t.Optional[str] = None

    cgroup: t.Optional[CGroupVersion] = None

    audit: t.Optional[AuditMode] = None



    def get_defaults(self, context: HostContext) -> DockerCompletionConfig:

        

        return filter_completion(docker_completion()).get(self.name) or DockerCompletionConfig(

            name=self.name,

            image=self.name,

            placeholder=True,

        )



    def get_default_targets(self, context: HostContext) -> list[ControllerConfig]:

        

        if self.name in filter_completion(docker_completion()):

            defaults = self.get_defaults(context)

            pythons = {version: defaults.get_python_path(version) for version in defaults.supported_pythons}

        else:

            pythons = {context.controller_config.python.version: context.controller_config.python.path}



        return [ControllerConfig(python=NativePythonConfig(version=version, path=path)) for version, path in pythons.items()]



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, DockerCompletionConfig)



        super().apply_defaults(context, defaults)



        self.name = defaults.name

        self.image = defaults.image



        if self.seccomp is None:

            self.seccomp = defaults.seccomp



        if self.cgroup is None:

            self.cgroup = defaults.cgroup_enum



        if self.audit is None:

            self.audit = defaults.audit_enum



        if self.privileged is None:

            self.privileged = False



    @property

    def is_managed(self) -> bool:

        

        return True



    @property

    def have_root(self) -> bool:

        

        return True





@dataclasses.dataclass

class PosixRemoteConfig(RemoteConfig, ControllerHostConfig, PosixConfig):

    



    become: t.Optional[str] = None



    def get_defaults(self, context: HostContext) -> PosixRemoteCompletionConfig:

        

                                                                                                    

        return filter_completion(remote_completion()).get(self.name) or remote_completion().get(self.platform) or PosixRemoteCompletionConfig(

            name=self.name,

            placeholder=True,

        )



    def get_default_targets(self, context: HostContext) -> list[ControllerConfig]:

        

        if self.name in filter_completion(remote_completion()):

            defaults = self.get_defaults(context)

            pythons = {version: defaults.get_python_path(version) for version in defaults.supported_pythons}

        else:

            pythons = {context.controller_config.python.version: context.controller_config.python.path}



        return [ControllerConfig(python=NativePythonConfig(version=version, path=path)) for version, path in pythons.items()]



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, PosixRemoteCompletionConfig)



        super().apply_defaults(context, defaults)



        self.become = self.become or defaults.become



    @property

    def have_root(self) -> bool:

        

        return True





@dataclasses.dataclass

class WindowsConfig(HostConfig, metaclass=abc.ABCMeta):

    





@dataclasses.dataclass

class WindowsRemoteConfig(RemoteConfig, WindowsConfig):

    



    connection: t.Optional[str] = None



    def get_defaults(self, context: HostContext) -> WindowsRemoteCompletionConfig:

        

        return filter_completion(windows_completion()).get(self.name) or windows_completion().get(self.platform)



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, WindowsRemoteCompletionConfig)



        super().apply_defaults(context, defaults)



        self.connection = self.connection or defaults.connection





@dataclasses.dataclass

class WindowsInventoryConfig(InventoryConfig, WindowsConfig):

    





@dataclasses.dataclass

class NetworkConfig(HostConfig, metaclass=abc.ABCMeta):

    





@dataclasses.dataclass

class NetworkRemoteConfig(RemoteConfig, NetworkConfig):

    



    collection: t.Optional[str] = None

    connection: t.Optional[str] = None



    def get_defaults(self, context: HostContext) -> NetworkRemoteCompletionConfig:

        

        return filter_completion(network_completion()).get(self.name) or NetworkRemoteCompletionConfig(

            name=self.name,

            placeholder=True,

        )



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, NetworkRemoteCompletionConfig)



        super().apply_defaults(context, defaults)



        self.collection = self.collection or defaults.collection

        self.connection = self.connection or defaults.connection





@dataclasses.dataclass

class NetworkInventoryConfig(InventoryConfig, NetworkConfig):

    





@dataclasses.dataclass

class OriginConfig(ControllerHostConfig, PosixConfig):

    



    def get_defaults(self, context: HostContext) -> OriginCompletionConfig:

        

        return OriginCompletionConfig()



    def get_default_targets(self, context: HostContext) -> list[ControllerConfig]:

        

        return [ControllerConfig(python=NativePythonConfig(version=version, path=path)) for version, path in get_available_python_versions().items()]



    @property

    def have_root(self) -> bool:

        

        return os.getuid() == 0





@dataclasses.dataclass

class ControllerConfig(PosixConfig):

    



    controller: t.Optional[PosixConfig] = None



    def get_defaults(self, context: HostContext) -> PosixCompletionConfig:

        

        return context.controller_config.get_defaults(context)



    def apply_defaults(self, context: HostContext, defaults: CompletionConfig) -> None:

        

        assert isinstance(defaults, PosixCompletionConfig)



        self.controller = context.controller_config



        if not self.python and not defaults.supported_pythons:

                                                                                                                                                     

            self.python = context.controller_config.python



        super().apply_defaults(context, defaults)



    @property

    def is_managed(self) -> bool:

        

        return self.controller.is_managed



    @property

    def have_root(self) -> bool:

        

        return self.controller.have_root





class FallbackReason(enum.Enum):

    



    ENVIRONMENT = enum.auto()

    PYTHON = enum.auto()





@dataclasses.dataclass(frozen=True)

class FallbackDetail:

    



    reason: FallbackReason

    message: str





@dataclasses.dataclass(frozen=True)

class HostSettings:

    



    controller: ControllerHostConfig

    targets: list[HostConfig]

    skipped_python_versions: list[str]

    filtered_args: list[str]

    controller_fallback: t.Optional[FallbackDetail]



    def serialize(self, path: str) -> None:

        

        with open_binary_file(path, 'wb') as settings_file:

            pickle.dump(self, settings_file)



    @staticmethod

    def deserialize(path: str) -> HostSettings:

        

        with open_binary_file(path) as settings_file:

            return pickle.load(settings_file)



    def apply_defaults(self) -> None:

        

        context = HostContext(controller_config=None)

        self.controller.apply_defaults(context, self.controller.get_defaults(context))



        for target in self.targets:

            context = HostContext(controller_config=self.controller)

            target.apply_defaults(context, target.get_defaults(context))

