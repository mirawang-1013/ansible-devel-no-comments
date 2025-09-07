



from __future__ import annotations



import json



try:

                    

    from sys import real_prefix                              

except ImportError:

    real_prefix = None



try:

                               

    from sys import base_exec_prefix

except ImportError:

    base_exec_prefix = None



print(json.dumps(dict(

    real_prefix=real_prefix or base_exec_prefix,

)))

