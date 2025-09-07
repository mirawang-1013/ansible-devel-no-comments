



from __future__ import annotations



import collections.abc as c



from .config import (

    CommonConfig,

)





class CommonCache:

    



    def __init__(self, args: CommonConfig) -> None:

        self.args = args



    def get[TValue](self, key: str, factory: c.Callable[[], TValue]) -> TValue:

        

        if key not in self.args.cache:

            self.args.cache[key] = factory()



        return self.args.cache[key]



    def get_with_args[TValue](self, key: str, factory: c.Callable[[CommonConfig], TValue]) -> TValue:

        

        if key not in self.args.cache:

            self.args.cache[key] = factory(self.args)



        return self.args.cache[key]

