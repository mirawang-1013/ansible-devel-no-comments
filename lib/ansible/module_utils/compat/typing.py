

from __future__ import annotations



                                                        



                                                                                                

                                                       



TYPE_CHECKING = False



try:

    from typing_extensions import *

except Exception:                                

    pass



try:

    from typing import *                                     

except Exception:                                

    pass





                                                                                                                                     

from .._internal._patches import _dataclass_annotation_patch



_dataclass_annotation_patch.DataclassesIsTypePatch.patch()

