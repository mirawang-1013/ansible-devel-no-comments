



from __future__ import annotations as _annotations



import contextlib as _contextlib

import json as _json

import typing as _t



from unittest import mock as _mock



from ansible.module_utils.common import json as _common_json

from . import basic as _basic





@_contextlib.contextmanager

def patch_module_args(args: dict[str, _t.Any] | None = None) -> _t.Iterator[None]:

    

    if not isinstance(args, (dict, type(None))):

        raise TypeError("The `args` arg must be a dict or None.")



    args = dict(ANSIBLE_MODULE_ARGS=args or {})

    profile = 'legacy'                                                                                           



    encoder = _common_json.get_module_encoder(profile, _common_json.Direction.CONTROLLER_TO_MODULE)

    args = _json.dumps(args, cls=encoder).encode()



    with _mock.patch.object(_basic, '_ANSIBLE_ARGS', args), _mock.patch.object(_basic, '_ANSIBLE_PROFILE', profile):

        yield

