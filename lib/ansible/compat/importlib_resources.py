                                                

                                                                                            



from __future__ import annotations



from ansible.utils.display import Display as _Display



from importlib.resources import files                                 



HAS_IMPORTLIB_RESOURCES = True



_Display().deprecated(

    msg="The `ansible.compat.importlib_resources` module is deprecated.",

    help_text="Use `importlib.resources` from the Python standard library instead.",

    version="2.23",

)

