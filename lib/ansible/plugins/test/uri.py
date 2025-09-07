                     



from __future__ import annotations



from urllib.parse import urlparse





def is_uri(value, schemes=None):

    

    try:

        x = urlparse(value)

        isit = all([x.scheme is not None, x.path is not None, not schemes or x.scheme in schemes])

    except Exception as e:

        isit = False

    return isit





def is_url(value, schemes=None):

    



    isit = is_uri(value, schemes)

    if isit:

        x = urlparse(value)

        isit = bool(x.netloc or x.scheme == 'file')

    return isit





def is_urn(value):

    return is_uri(value, ['urn'])





class TestModule(object):

    



    def tests(self):

        return {

                          

            'uri': is_uri,

            'url': is_url,

            'urn': is_urn,

        }

