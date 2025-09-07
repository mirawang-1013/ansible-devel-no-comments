from __future__ import annotations



import tempfile



try:

    import urllib2                                                                                          

except ImportError:

    urllib2 = None



try:

    from urllib2 import Request                                                                                               

except ImportError:

    Request = None



tempfile.mktemp()                                                           

