                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import collections.abc as c

import typing as t



from ansible.module_utils._internal import _datatag



if t.TYPE_CHECKING:

    from ansible.inventory.manager import InventoryManager

    from ansible.parsing.dataloader import DataLoader

    from ansible._internal._templating._jinja_common import Marker

    from ansible.vars.manager import VariableManager





__all__ = ['HostVars', 'HostVarsVars']





class HostVars(c.Mapping):

    

    def __init__(self, inventory: InventoryManager, variable_manager: VariableManager, loader: DataLoader) -> None:

        self._inventory = inventory

        self._loader = loader

        self._variable_manager = variable_manager



        variable_manager._hostvars = self



    def raw_get(self, host_name: str) -> dict[str, t.Any] | Marker:

        

                                                                            

        host = self._inventory.get_host(host_name)



        if host is None:

            from ansible._internal._templating import _jinja_bits



            return _jinja_bits._undef(f"hostvars[{host_name!r}]")



        return self._variable_manager.get_vars(host=host, include_hostvars=False)



    def __getitem__(self, key: str) -> HostVarsVars | Marker:

        data = self.raw_get(key)



        from ansible._internal._templating import _jinja_bits



        if isinstance(data, _jinja_bits.Marker):

            return data



        return HostVarsVars(data, loader=self._loader, host=key)



    def __contains__(self, item: object) -> bool:

                                                                            

        return self._inventory.get_host(item) is not None



    def __iter__(self) -> t.Iterator[str]:

        yield from self._inventory.hosts



    def __len__(self) -> int:

        return len(self._inventory.hosts)



    def __deepcopy__(self, memo: t.Any) -> HostVars:

                                                                                                           

                                                                              

        return self





class HostVarsVars(c.Mapping):

    



    def __init__(self, variables: dict[str, t.Any], loader: DataLoader | None, host: str) -> None:

        from ansible._internal._templating import _engine



        self._vars = variables

        self._templar = _engine.TemplateEngine(variables=variables, loader=loader)

        self._host = host



    def __getitem__(self, key: str) -> t.Any:

        return self._templar.template(self._vars[key])



    def __contains__(self, item: object) -> bool:

        return item in self._vars



    def __iter__(self) -> t.Iterator[str]:

        yield from self._vars



    def __len__(self) -> int:

        return len(self._vars)



    def __repr__(self) -> str:

        return f'HostVarsVars({self._host=!r}, ...)'



    def __deepcopy__(self, memo: t.Any) -> HostVarsVars:

                                                                                                    

                                                                              

        return self





                                                                                                 

_datatag._untaggable_types.update({HostVars, HostVarsVars})

