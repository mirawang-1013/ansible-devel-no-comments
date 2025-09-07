



from __future__ import annotations



import argparse





def key_value_type(value: str) -> tuple[str, str]:

    

    return key_value(value)





def key_value(value: str) -> tuple[str, str]:

    

    parts = value.split('=')



    if len(parts) != 2:

        raise argparse.ArgumentTypeError('"%s" must be in the format "key=value"' % value)



    return parts[0], parts[1]

