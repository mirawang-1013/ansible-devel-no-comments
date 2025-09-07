



from __future__ import annotations



import sys

import typing as t



if t.TYPE_CHECKING:

    from pylint.lint import PyLinter





def _mask_finalizer_valueerror(ur: t.Any) -> None:

    

                                                                                          

                                                          

    if ur.exc_type is ValueError and 'generator already executing' in str(ur.exc_value):

        return



    sys.__unraisablehook__(ur)





def register(linter: PyLinter) -> None:                                   

    

    sys.unraisablehook = _mask_finalizer_valueerror

