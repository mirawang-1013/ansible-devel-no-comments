



from __future__ import annotations



import codecs

import dataclasses

import pathlib

import re





class CGroupPath:

    



    ROOT = '/sys/fs/cgroup'

    SYSTEMD = '/sys/fs/cgroup/systemd'

    SYSTEMD_RELEASE_AGENT = '/sys/fs/cgroup/systemd/release_agent'





class MountType:

    



    TMPFS = 'tmpfs'

    CGROUP_V1 = 'cgroup'

    CGROUP_V2 = 'cgroup2'





@dataclasses.dataclass(frozen=True)

class CGroupEntry:

    



    id: int

    subsystem: str

    path: pathlib.PurePosixPath



    @property

    def root_path(self) -> pathlib.PurePosixPath:

        

        return pathlib.PurePosixPath(CGroupPath.ROOT, self.subsystem)



    @property

    def full_path(self) -> pathlib.PurePosixPath:

        

        return pathlib.PurePosixPath(self.root_path, str(self.path).lstrip('/'))



    @classmethod

    def parse(cls, value: str) -> CGroupEntry:

        

        cid, subsystem, path = value.split(':', maxsplit=2)



        return cls(

            id=int(cid),

            subsystem=subsystem.removeprefix('name='),

            path=pathlib.PurePosixPath(path),

        )



    @classmethod

    def loads(cls, value: str) -> tuple[CGroupEntry, ...]:

        

        return tuple(cls.parse(line) for line in value.splitlines())





@dataclasses.dataclass(frozen=True)

class MountEntry:

    



    mount_id: int

    parent_id: int

    device_major: int

    device_minor: int

    root: pathlib.PurePosixPath

    path: pathlib.PurePosixPath

    options: tuple[str, ...]

    fields: tuple[str, ...]

    type: str

    source: pathlib.PurePosixPath

    super_options: tuple[str, ...]



    @classmethod

    def parse(cls, value: str) -> MountEntry:

        

                                                                

                                                                                                                       

        mount_id, parent_id, device_major_minor, root, path, options, *remainder = value.split(' ')

        fields = remainder[:-4]

        separator, mtype, source, super_options = remainder[-4:]



        assert separator == '-'



        device_major, device_minor = device_major_minor.split(':')



        return cls(

            mount_id=int(mount_id),

            parent_id=int(parent_id),

            device_major=int(device_major),

            device_minor=int(device_minor),

            root=_decode_path(root),

            path=_decode_path(path),

            options=tuple(options.split(',')),

            fields=tuple(fields),

            type=mtype,

            source=_decode_path(source),

            super_options=tuple(super_options.split(',')),

        )



    @classmethod

    def loads(cls, value: str) -> tuple[MountEntry, ...]:

        

        return tuple(cls.parse(line) for line in value.splitlines())





def _decode_path(value: str) -> pathlib.PurePosixPath:

    

                                                                                                                   

    path = re.sub(r'(\\[0-7]{3})', lambda m: codecs.decode(m.group(0).encode('ascii'), 'unicode_escape'), value)

    return pathlib.PurePosixPath(path)

