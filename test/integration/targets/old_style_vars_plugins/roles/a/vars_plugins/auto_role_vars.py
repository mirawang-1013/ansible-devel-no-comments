from __future__ import annotations



from ansible.plugins.vars import BaseVarsPlugin





class VarsModule(BaseVarsPlugin):

                

                              



    def get_vars(self, loader, path, entities):

        return {'auto_role_var': True}

