                       

                               

                                                                                            

from __future__ import annotations



from ansible.playbook.attribute import FieldAttribute





class Delegatable:

    delegate_to = FieldAttribute(isa='string')

    delegate_facts = FieldAttribute(isa='bool')



    def _post_validate_delegate_to(self, attr, value, templar):

        

        return value

