                       

                                                                                            



from __future__ import annotations



from abc import abstractmethod



from ansible.plugins import AnsiblePlugin





class HttpApiBase(AnsiblePlugin):

    def __init__(self, connection):

        super(HttpApiBase, self).__init__()



        self.connection = connection

        self._become = False

        self._become_pass = ''



    def set_become(self, become_context):

        self._become = become_context.become

        self._become_pass = getattr(become_context, 'become_pass') or ''



    def login(self, username, password):

        

        pass



    def logout(self):

        

        pass



    def update_auth(self, response, response_text):

        

        cookie = response.info().get('Set-Cookie')

        if cookie:

            return {'Cookie': cookie}



        return None



    def handle_httperror(self, exc):

        

        if exc.code == 401:

            if self.connection._auth:

                                                                    

                self.connection._auth = None

                self.login(self.connection.get_option('remote_user'), self.connection.get_option('password'))

                return True

            else:

                                                                    

                return False



        return exc



    @abstractmethod

    def send_request(self, data, **message_kwargs):

        

        pass

