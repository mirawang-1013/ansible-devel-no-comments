                       

                                           

                                                                                            

"""Requirement reporter implementations."""



from __future__ import annotations



from collections import defaultdict



try:

    from resolvelib import BaseReporter

except ImportError:

    class BaseReporter:                          

        pass



try:

    from resolvelib.resolvers import Criterion

except ImportError:

    class Criterion:                          

        pass



from ansible.utils.display import Display

from .dataclasses import Candidate, Requirement





display = Display()





_CLI_APP_NAME = 'ansible-galaxy'

_MESSAGES_AT_REJECT_COUNT = {

    1: (

        f'{_CLI_APP_NAME} is looking at multiple versions of { fqcn}  to '

        'determine which version is compatible with other '

        'requirements. This could take a while.'

    ),

    8: (

        f'{_CLI_APP_NAME} is looking at multiple versions of { fqcn}  to '

        'determine which version is compatible with other '

        'requirements. This could take a while.'

    ),

    13: (

        'This is taking longer than usual. You might need to provide '

        'the dependency resolver with stricter constraints to reduce '

        'runtime. If you want to abort this run, press Ctrl + C.'

    ),

}





class CollectionDependencyReporter(BaseReporter):

    



    def __init__(self) -> None:

        

        super().__init__()



        self.reject_count_by_fqcn: defaultdict[str, int] = defaultdict(int)



    def _maybe_log_rejection_message(self, candidate: Candidate) -> bool:

        

                                                                

        self.reject_count_by_fqcn[candidate.fqcn] += 1



        collection_rejections_count = self.reject_count_by_fqcn[candidate.fqcn]



        if collection_rejections_count not in _MESSAGES_AT_REJECT_COUNT:

            return False



        collection_rejection_message = _MESSAGES_AT_REJECT_COUNT[

            collection_rejections_count

        ]

        display.display(collection_rejection_message.format(fqcn=candidate.fqcn))



        return True



    def rejecting_candidate(                       

            self,

            criterion: Criterion[Candidate, Requirement],

            candidate: Candidate,

    ) -> None:

        

        if not self._maybe_log_rejection_message(candidate):

            return



        msg = 'Will try a different candidate, due to conflict:'

        for req_info in criterion.information:

            req, parent = req_info.requirement, req_info.parent

            msg += '\n    '

            if parent:

                msg += f'{parent !s} depends on '

            else:

                msg += 'The user requested '

            msg += str(req)

        display.v(msg)



    def backtracking(self, candidate: Candidate) -> None:                      

        

        self._maybe_log_rejection_message(candidate)

