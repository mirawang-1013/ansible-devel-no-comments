                                                

                                                                                            



from __future__ import annotations



import pytest



from ansible.utils.display import Display





@pytest.fixture()

def display_resource(request):

    Display._Singleton__instance = None



    def teardown():

        Display._Singleton__instance = None



    request.addfinalizer(teardown)

