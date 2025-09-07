from __future__ import annotations



import dataclasses

import os

import types

import typing as t



from ansible.module_utils._internal._datatag import _tag_dataclass_kwargs, AnsibleDatatagBase, AnsibleSingletonTagBase





@dataclasses.dataclass(**_tag_dataclass_kwargs)

class Origin(AnsibleDatatagBase):

    



    path: str | None = None

    """The path from which the tagged content originated."""

    description: str | None = None

    """A description of the origin, for display to users."""

    line_num: int | None = None

    """An optional line number, starting at 1."""

    col_num: int | None = None

    """An optional column number, starting at 1."""



    UNKNOWN: t.ClassVar[t.Self]



    @classmethod

    def get_or_create_tag(cls, value: t.Any, path: str | os.PathLike | None) -> Origin:

        

        if not (origin := cls.get_tag(value)):

            if path:

                origin = Origin(path=str(path))                                                               

            else:

                origin = Origin.UNKNOWN



        return origin



    def replace(

        self,

        path: str | types.EllipsisType = ...,

        description: str | types.EllipsisType = ...,

        line_num: int | None | types.EllipsisType = ...,

        col_num: int | None | types.EllipsisType = ...,

    ) -> t.Self:

        

        return dataclasses.replace(

            self,

            **{

                key: value

                for key, value in dict(

                    path=path,

                    description=description,

                    line_num=line_num,

                    col_num=col_num,

                ).items()

                if value is not ...

            },                          

        )



    def _post_validate(self) -> None:

        if self.path:

            if not self.path.startswith('/'):

                raise RuntimeError('The `src` field must be an absolute path.')

        elif not self.description:

            raise RuntimeError('The `src` or `description` field must be specified.')



    def __str__(self) -> str:

        

        if self.path:

            value = self.path

        else:

            value = self.description



        if self.line_num and self.line_num > 0:

            value += f':{self.line_num}'



            if self.col_num and self.col_num > 0:

                value += f':{self.col_num}'



        if self.path and self.description:

            value += f' ({self.description})'



        return value





Origin.UNKNOWN = Origin(description='<unknown>')





@dataclasses.dataclass(**_tag_dataclass_kwargs)

class VaultedValue(AnsibleDatatagBase):

    



    ciphertext: str



    def _get_tag_to_propagate(self, src: t.Any, value: object, *, value_type: t.Optional[type] = None) -> t.Self | None:

                                                                                                    

                                                                                             

                                                                                                              

                                                                                   



                                                                                                            

                      

                                                                                                               

                                                                                                                   



        if src == value:                                               

            return self                                                                      



        return self.get_tag(value)                                                      





@dataclasses.dataclass(**_tag_dataclass_kwargs)

class TrustedAsTemplate(AnsibleSingletonTagBase):

    





@dataclasses.dataclass(**_tag_dataclass_kwargs)

class SourceWasEncrypted(AnsibleSingletonTagBase):

    

