 

                       

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  

 

from __future__ import annotations



from abc import abstractmethod

from functools import wraps



from ansible.errors import AnsibleError

from ansible.plugins import AnsiblePlugin

from ansible.module_utils.common.text.converters import to_native

from ansible.module_utils.basic import missing_required_lib



try:

    from ncclient.operations import RPCError

    from ncclient.xml_ import to_xml, to_ele, NCElement

    HAS_NCCLIENT = True

    NCCLIENT_IMP_ERR = None

                                                                               

                                                              

                                                     

except Exception as err:

    HAS_NCCLIENT = False

    NCCLIENT_IMP_ERR = err



try:

    from lxml.etree import Element, SubElement, tostring, fromstring

except ImportError:

    from xml.etree.ElementTree import Element, SubElement, tostring, fromstring





def ensure_ncclient(func):

    @wraps(func)

    def wrapped(self, *args, **kwargs):

        if not HAS_NCCLIENT:

            raise AnsibleError("%s: %s" % (missing_required_lib('ncclient'), to_native(NCCLIENT_IMP_ERR)))

        return func(self, *args, **kwargs)

    return wrapped





class NetconfBase(AnsiblePlugin):

    



    __rpc__ = ['rpc', 'get_config', 'get', 'edit_config', 'validate', 'copy_config', 'dispatch', 'lock', 'unlock',

               'discard_changes', 'commit', 'get_schema', 'delete_config', 'get_device_operations']



    def __init__(self, connection):

        super(NetconfBase, self).__init__()

        self._connection = connection



    @property

    def m(self):

        return self._connection.manager



    def rpc(self, name):

        

        try:

            obj = to_ele(name)

            resp = self.m.rpc(obj)

            return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml

        except RPCError as exc:

            msg = exc.xml

            raise Exception(to_xml(msg))



    def get_config(self, source=None, filter=None):

        

        if isinstance(filter, list):

            filter = tuple(filter)



        if not source:

            source = 'running'

        resp = self.m.get_config(source=source, filter=filter)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def get(self, filter=None, with_defaults=None):

        

        if isinstance(filter, list):

            filter = tuple(filter)

        resp = self.m.get(filter=filter, with_defaults=with_defaults)

        response = resp.data_xml if hasattr(resp, 'data_xml') else resp.xml

        return response



    def edit_config(self, config=None, format='xml', target='candidate', default_operation=None, test_option=None, error_option=None):

        

        if config is None:

            raise ValueError('config value must be provided')

        resp = self.m.edit_config(config, format=format, target=target, default_operation=default_operation, test_option=test_option,

                                  error_option=error_option)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def validate(self, source='candidate'):

        

        resp = self.m.validate(source=source)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def copy_config(self, source, target):

        

        resp = self.m.copy_config(source, target)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def dispatch(self, rpc_command=None, source=None, filter=None):

        

        if rpc_command is None:

            raise ValueError('rpc_command value must be provided')



        resp = self.m.dispatch(fromstring(rpc_command), source=source, filter=filter)



        if isinstance(resp, NCElement):

                                                                         

                                                                           

            result = resp.data_xml

        elif hasattr(resp, 'data_ele') and resp.data_ele:

                                                                           

                                    

            result = resp.data_xml

        else:

                                                                                      

            result = resp.xml



        return result



    def lock(self, target="candidate"):

        

        resp = self.m.lock(target=target)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def unlock(self, target="candidate"):

        

        resp = self.m.unlock(target=target)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def discard_changes(self):

        

        resp = self.m.discard_changes()

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def commit(self, confirmed=False, timeout=None, persist=None):

        

        resp = self.m.commit(confirmed=confirmed, timeout=timeout, persist=persist)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def get_schema(self, identifier=None, version=None, format=None):

        

        resp = self.m.get_schema(identifier, version=version, format=format)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def delete_config(self, target):

        

        resp = self.m.delete_config(target)

        return resp.data_xml if hasattr(resp, 'data_xml') else resp.xml



    def locked(self, target):

        return self.m.locked(target)



    @abstractmethod

    def get_capabilities(self):

        

        pass



    @staticmethod

    def guess_network_os(obj):

        

        pass



    def get_base_rpc(self):

        

        return self.__rpc__



    def put_file(self, source, destination):

        

        pass



    def fetch_file(self, source, destination):

        

        pass



    def get_device_operations(self, server_capabilities):

        

        operations = {}

        capabilities = '\n'.join(server_capabilities)

        operations['supports_commit'] = ':candidate' in capabilities

        operations['supports_defaults'] = ':with-defaults' in capabilities

        operations['supports_confirm_commit'] = ':confirmed-commit' in capabilities

        operations['supports_startup'] = ':startup' in capabilities

        operations['supports_xpath'] = ':xpath' in capabilities

        operations['supports_writable_running'] = ':writable-running' in capabilities

        operations['supports_validate'] = ':validate' in capabilities



        operations['lock_datastore'] = []

        if operations['supports_writable_running']:

            operations['lock_datastore'].append('running')



        if operations['supports_commit']:

            operations['lock_datastore'].append('candidate')



        if operations['supports_startup']:

            operations['lock_datastore'].append('startup')



        operations['supports_lock'] = bool(operations['lock_datastore'])



        return operations



                                                                

