                       

                                           

                                                                                            

"""Requirement provider interfaces."""



from __future__ import annotations



import functools

import typing as t



if t.TYPE_CHECKING:

    from ansible.galaxy.collection.concrete_artifact_manager import (

        ConcreteArtifactsManager,

    )

    from ansible.galaxy.collection.galaxy_api_proxy import MultiGalaxyAPIProxy

    from ansible.galaxy.api import GalaxyAPI



from ansible.galaxy.collection.gpg import get_signature_from_source

from ansible.galaxy.dependency_resolution.dataclasses import (

    Candidate,

    Requirement,

)

from ansible.galaxy.dependency_resolution.versioning import (

    is_pre_release,

    meets_requirements,

)

from ansible.utils.version import SemanticVersion, LooseVersion



try:

    from resolvelib import AbstractProvider

    from resolvelib import __version__ as resolvelib_version

except ImportError:

    class AbstractProvider:                          

        pass



    resolvelib_version = '0.0.0'





                                                                                                                                        

RESOLVELIB_LOWERBOUND = SemanticVersion("0.5.3")

RESOLVELIB_UPPERBOUND = SemanticVersion("2.0.0")

RESOLVELIB_VERSION = SemanticVersion.from_loose_version(LooseVersion(resolvelib_version))





class CollectionDependencyProviderBase(AbstractProvider):

    



    def __init__(

            self,                                          

            apis,                             

            concrete_artifacts_manager=None,                                  

            preferred_candidates=None,                               

            with_deps=True,              

            with_pre_releases=False,              

            upgrade=False,              

            include_signatures=True,              

    ):                       

        

        self._api_proxy = apis

        self._make_req_from_dict = functools.partial(

            Requirement.from_requirement_dict,

            art_mgr=concrete_artifacts_manager,

        )

        self._preferred_candidates = set(preferred_candidates or ())

        self._with_deps = with_deps

        self._with_pre_releases = with_pre_releases

        self._upgrade = upgrade

        self._include_signatures = include_signatures



    def identify(self, requirement_or_candidate):

                                                        

        

        return requirement_or_candidate.canonical_package_id



    def get_preference(self, *args, **kwargs):

                                                     

        

        raise NotImplementedError



    def _get_preference(self, candidates):

                                                        

        if any(

                candidate in self._preferred_candidates

                for candidate in candidates

        ):

                                                                       

                                                           

            return float('-inf')

        return len(candidates)



    def find_matches(self, *args, **kwargs):

                                                 

        

        raise NotImplementedError



    def _find_matches(self, requirements):

                                                      

                                                                    

                                                                     

                                                                       

                                                           

        first_req = requirements[0]

        fqcn = first_req.fqcn

                                               

        version_req = "A SemVer-compliant version or '*' is required. See https://semver.org to learn how to compose it correctly. "

        version_req += "This is an issue with the collection."



                                                                                                                        

                                                                                    

        preinstalled_candidates = set()

        if not self._upgrade and first_req.type == 'galaxy':

            preinstalled_candidates = {

                candidate for candidate in self._preferred_candidates

                if candidate.fqcn == fqcn and

                all(self.is_satisfied_by(requirement, candidate) for requirement in requirements)

            }

        try:

            coll_versions = [] if preinstalled_candidates else self._api_proxy.get_collection_versions(first_req)                                             

        except TypeError as exc:

            if first_req.is_concrete_artifact:

                                                              

                raise ValueError(

                    f"Invalid version found for the collection '{first_req}'. {version_req}"

                ) from exc

                                                   

            raise



        if first_req.is_concrete_artifact:

                                                                                     

                                                                  



                                                                                   

            for version, req_src in coll_versions:

                version_err = f"Invalid version found for the collection '{first_req}': {version} ({type(version)}). {version_req}"

                                                                                               

                                                                                              

                                                                                              

                                                                                                

                                                                                             

                                                                                                

                                                                                            

                                                                                                

                                                                                            

                                                                                               

                                                       

                if not isinstance(version, str):

                    raise ValueError(version_err)

                elif version != '*':

                    try:

                        SemanticVersion(version)

                    except ValueError as ex:

                        raise ValueError(version_err) from ex



            return [

                Candidate(fqcn, version, _none_src_server, first_req.type, None)

                for version, _none_src_server in coll_versions

            ]



        latest_matches = []

        signatures = []

        extra_signature_sources = []                   



        discarding_pre_releases_acceptable = any(

            not is_pre_release(candidate_version)

            for candidate_version, _src_server in coll_versions

        )



                                                                               

                                                                          

                                                                               

        all_pinned_requirement_version_numbers = {

                                                                             

                                                                        

                                                                             

                                         

                                                                       

                                                                     

            requirement.ver.lstrip('=').strip()

            for requirement in requirements

            if requirement.is_pinned

        } if discarding_pre_releases_acceptable else set()



        for version, src_server in coll_versions:

            tmp_candidate = Candidate(fqcn, version, src_server, 'galaxy', None)



            for requirement in requirements:

                candidate_satisfies_requirement = self.is_satisfied_by(

                    requirement, tmp_candidate,

                )

                if not candidate_satisfies_requirement:

                    break



                should_disregard_pre_release_candidate = (

                                                                        

                                            

                                                                               

                                                                            

                                                                            

                                                        

                                                                           

                                                                               

                                                                        

                                                                            

                                                                            

                                                                               

                                                                              

                                                                              

                                                                              

                                                            

                    is_pre_release(tmp_candidate.ver)

                    and discarding_pre_releases_acceptable

                    and not (

                        self._with_pre_releases

                        or tmp_candidate.is_concrete_artifact

                        or version in all_pinned_requirement_version_numbers

                    )

                )

                if should_disregard_pre_release_candidate:

                    break



                       

                                                        

                                                                                                                                                           

                                                        

                   

                                                            

                           



                if not self._include_signatures:

                    continue



                extra_signature_sources.extend(requirement.signature_sources or [])



            else:                                                            

                if self._include_signatures:

                    for extra_source in extra_signature_sources:

                        signatures.append(get_signature_from_source(extra_source))

                latest_matches.append(

                    Candidate(fqcn, version, src_server, 'galaxy', frozenset(signatures))

                )



        latest_matches.sort(

            key=lambda candidate: (

                SemanticVersion(candidate.ver), candidate.src,

            ),

            reverse=True,                                         

        )



        if not preinstalled_candidates:

            preinstalled_candidates = {

                candidate for candidate in self._preferred_candidates

                if candidate.fqcn == fqcn and

                (

                                                      

                    all(self.is_satisfied_by(requirement, candidate) for requirement in requirements) and

                    (

                        not self._upgrade or

                                                          

                        all(SemanticVersion(latest.ver) <= SemanticVersion(candidate.ver) for latest in latest_matches)

                    )

                )

            }



        return list(preinstalled_candidates) + latest_matches



    def is_satisfied_by(self, requirement, candidate):

                                                

        

                                                                    

                                                                                              

        if (

                requirement.is_virtual or

                candidate.is_virtual or

                requirement.ver == '*'

        ):

            return True



        return meets_requirements(

            version=candidate.ver,

            requirements=requirement.ver,

        )



    def get_dependencies(self, candidate):

                                              

        

                                                                      

                                                                   

                                                                   

                                                                

                                 

                                                                        

        req_map = self._api_proxy.get_collection_dependencies(candidate)



                                                                     

                                                                      

                                                                          

                                                                      

                                                                         

                                                                        

                                                               

         

                                                                    

                                                               

        if not self._with_deps and not candidate.is_virtual:

            return []



        return [

            self._make_req_from_dict({'name': dep_name, 'version': dep_req})

            for dep_name, dep_req in req_map.items()

        ]





                                                                         

class CollectionDependencyProvider050(CollectionDependencyProviderBase):

    def find_matches(self, requirements):                          

                                                      

        return self._find_matches(requirements)



    def get_preference(self, resolution, candidates, information):                          

                                                                                                   

        return self._get_preference(candidates)





class CollectionDependencyProvider060(CollectionDependencyProviderBase):

    def find_matches(self, identifier, requirements, incompatibilities):                          

                                                                                                                          

        return [

            match for match in self._find_matches(list(requirements[identifier]))

            if not any(match.ver == incompat.ver for incompat in incompatibilities[identifier])

        ]



    def get_preference(self, resolution, candidates, information):                          

                                                                                                   

        return self._get_preference(candidates)





class CollectionDependencyProvider070(CollectionDependencyProvider060):

    def get_preference(self, identifier, resolutions, candidates, information):                          

                                                                                                                                        

        return self._get_preference(list(candidates[identifier]))





class CollectionDependencyProvider080(CollectionDependencyProvider060):

    def get_preference(self, identifier, resolutions, candidates, information, backtrack_causes):                          

                                                                                                                                                    

        return self._get_preference(list(candidates[identifier]))





def _get_provider():                                               

    if RESOLVELIB_VERSION >= SemanticVersion("0.8.0"):

        return CollectionDependencyProvider080

    if RESOLVELIB_VERSION >= SemanticVersion("0.7.0"):

        return CollectionDependencyProvider070

    if RESOLVELIB_VERSION >= SemanticVersion("0.6.0"):

        return CollectionDependencyProvider060

    return CollectionDependencyProvider050





CollectionDependencyProvider = _get_provider()

