



from __future__ import annotations



import dataclasses

import importlib

import json

import os

import pathlib



import typing as t





@dataclasses.dataclass(frozen=True)

class Options:

    



    module: str = 'pydevd'

    """The Python module which will be imported and which provides the `settrace` method."""

    settrace: dict[str, object] = dataclasses.field(default_factory=dict)

    """The options to pass to the `{module}.settrace` method."""

    source_mapping: dict[str, str] = dataclasses.field(default_factory=dict)

    """
    A mapping of source paths to provide to pydevd.
    This setting is used internally by AnsiballZ and is not required unless Ansible CLI commands are run from a different system than your IDE.
    In that scenario, use this setting instead of configuring source mapping in your IDE.
    The key is a path known to the IDE.
    The value is the same path as known to the Ansible CLI.
    Both file paths and directories are supported.
    """





def run(args: dict[str, t.Any]) -> None:                   

    



    options = Options(**args)

    temp_dir = pathlib.Path(__file__).parent.parent.parent.parent.parent.parent

    path_mapping = [[key, str(temp_dir / value)] for key, value in options.source_mapping.items()]



    os.environ['PATHS_FROM_ECLIPSE_TO_PYTHON'] = json.dumps(path_mapping)



    debugging_module = importlib.import_module(options.module)

    debugging_module.settrace(**options.settrace)



    pass                                                                                                   

