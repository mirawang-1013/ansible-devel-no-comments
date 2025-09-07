                             

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import collections.abc as c



from ansible.playbook import Play

from ansible.playbook.block import Block

from ansible.playbook.role import Role

from ansible.playbook.task import Task

from ansible._internal._templating._engine import TemplateEngine

from ansible.utils.display import Display



display = Display()





def get_reserved_names(include_private: bool = True) -> set[str]:

    



    public = set(TemplateEngine().environment.globals.keys())

    private = set()



                                                                           

    class_list = [Play, Role, Block, Task]



    for aclass in class_list:

                                                                  

        for name, attr in aclass.fattributes.items():

            if attr.private:

                private.add(name)

            else:

                public.add(name)



                                          

    if 'action' in public:

        public.add('local_action')



                        

                                                                  

    if 'loop' in private or 'loop' in public:

        public.add('with_')



    if include_private:

        result = public.union(private)

    else:

        result = public



    result.discard('gather_subset')



    return result





def warn_if_reserved(myvars: c.Iterable[str], additional: c.Iterable[str] | None = None) -> None:

    

    if additional is None:

        reserved = _RESERVED_NAMES

    else:

        reserved = _RESERVED_NAMES.union(additional)



    varnames = set(myvars)

    varnames.discard('vars')                                                 



    if conflicts := varnames.intersection(reserved):

                                                                                                               

                                                                                                                                          

        for varname in (name for name in myvars if name in conflicts):

            display.warning(f'Found variable using reserved name {varname!r}.', obj=varname)





def is_reserved_name(name: str) -> bool:

    return name in _RESERVED_NAMES





_RESERVED_NAMES = frozenset(get_reserved_names())

