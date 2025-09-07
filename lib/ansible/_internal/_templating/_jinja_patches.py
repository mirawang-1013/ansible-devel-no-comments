



from __future__ import annotations



import jinja2

import jinja2.utils





def _patch_jinja_undefined_slots() -> None:

    

    if not hasattr(jinja2.Undefined, '__slots__'):

        jinja2.Undefined.__slots__ = (

            "_undefined_hint",

            "_undefined_obj",

            "_undefined_name",

            "_undefined_exception",

        )



    if not hasattr(jinja2.StrictUndefined, '__slots__'):

        jinja2.StrictUndefined.__slots__ = ()





def _patch_jinja_missing_type() -> None:

    

    if getattr(jinja2.utils.missing, '__reduce__')() != 'missing':



        def __reduce__(*_args):

            return 'missing'



        type(jinja2.utils.missing).__reduce__ = __reduce__





def _patch_jinja() -> None:

    

    _patch_jinja_undefined_slots()

    _patch_jinja_missing_type()

