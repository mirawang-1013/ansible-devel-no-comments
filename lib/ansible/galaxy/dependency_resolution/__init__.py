                       

                                           

                                                                                            

"""Dependency resolution machinery."""



from __future__ import annotations



import typing as t



if t.TYPE_CHECKING:

    from ansible.galaxy.api import GalaxyAPI

    from ansible.galaxy.collection.concrete_artifact_manager import (

        ConcreteArtifactsManager,

    )

    from ansible.galaxy.dependency_resolution.dataclasses import Candidate



from ansible.galaxy.collection.galaxy_api_proxy import MultiGalaxyAPIProxy

from ansible.galaxy.dependency_resolution.providers import CollectionDependencyProvider

from ansible.galaxy.dependency_resolution.reporters import CollectionDependencyReporter

from ansible.galaxy.dependency_resolution.resolvers import CollectionDependencyResolver





def build_collection_dependency_resolver(

        galaxy_apis,                               

        concrete_artifacts_manager,                                  

        preferred_candidates=None,                               

        with_deps=True,              

        with_pre_releases=False,              

        upgrade=False,              

        include_signatures=True,              

        offline=False,              

):                                               

    

    return CollectionDependencyResolver(

        CollectionDependencyProvider(

            apis=MultiGalaxyAPIProxy(galaxy_apis, concrete_artifacts_manager, offline=offline),

            concrete_artifacts_manager=concrete_artifacts_manager,

            preferred_candidates=preferred_candidates,

            with_deps=with_deps,

            with_pre_releases=with_pre_releases,

            upgrade=upgrade,

            include_signatures=include_signatures,

        ),

        CollectionDependencyReporter(),

    )

