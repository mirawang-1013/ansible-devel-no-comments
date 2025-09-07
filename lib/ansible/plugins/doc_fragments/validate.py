                       



                                   

                                                                                            

from __future__ import annotations





class ModuleDocFragment(object):

                                     

    DOCUMENTATION = r"""
options:
  validate:
    description:
    - The validation command to run before copying the updated file into the final destination.
    - A temporary file path is used to validate, passed in through C(%s) which must be present as in the examples below.
    - Also, the command is passed securely so shell features such as expansion and pipes will not work.
    - For an example on how to handle more complex validation than what this
      option provides, see R(handling complex validation,complex_configuration_validation).
    type: str
"""

