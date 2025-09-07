from __future__ import annotations



import socket



from ansible.module_utils._internal._datatag._tags import Deprecated





def test_getaddrinfo() -> None:

    

                                                                                        

    socket.getaddrinfo('localhost', Deprecated(msg='').tag(22))

