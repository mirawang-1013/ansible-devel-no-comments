                                      

                                                                                            



from __future__ import annotations



import ast



import yaml



from ansible import constants as C

from ansible.errors import AnsibleError, AnsibleParserError

from ansible.module_utils.common.text.converters import to_text, to_native

from ansible.parsing.yaml.loader import AnsibleLoader

from ansible.utils.display import Display

from ansible._internal._datatag import _tags



display = Display()





string_to_vars = {

    'DOCUMENTATION': 'doc',

    'EXAMPLES': 'plainexamples',

    'RETURN': 'returndocs',

    'ANSIBLE_METADATA': 'metadata',                                                   

}





def _init_doc_dict():

    

    return {k: None for k in string_to_vars.values()}





def read_docstring_from_yaml_file(filename, verbose=True, ignore_errors=True):

    



    data = _init_doc_dict()

    file_data = {}



    try:

        with open(filename, 'rb') as yamlfile:

            file_data = yaml.load(yamlfile, Loader=AnsibleLoader)

    except Exception as ex:

        msg = f"Unable to parse yaml file {filename}"

                                                                                                    

        if not ignore_errors:

            raise AnsibleParserError(f'{msg}.') from ex

        elif verbose:

            display.error(f'{msg}: {ex}')



    if file_data:

        for key in string_to_vars:

            data[string_to_vars[key]] = file_data.get(key, None)



    return data





def read_docstring_from_python_file(filename, verbose=True, ignore_errors=True):

    

    data = _init_doc_dict()



    try:

        with open(filename, 'rb') as b_module_data:

            M = ast.parse(b_module_data.read())



        for child in M.body:

            if isinstance(child, ast.Assign):

                for t in child.targets:

                    try:

                        theid = t.id

                    except AttributeError:

                                                                                   

                        display.warning("Building documentation, failed to assign id for %s on %s, skipping" % (t, filename))

                        continue



                    if theid in string_to_vars:

                        varkey = string_to_vars[theid]

                        if isinstance(child.value, ast.Dict):

                            data[varkey] = ast.literal_eval(child.value)

                        else:

                            if theid == 'EXAMPLES':

                                                                                                            

                                                                                                       

                                data[varkey] = to_text(child.value.value)

                            else:

                                                                             

                                child_value = _tags.Origin(path=filename, line_num=child.value.lineno).tag(child.value.value)

                                data[varkey] = yaml.load(child_value, Loader=AnsibleLoader)



                        display.debug('Documentation assigned: %s' % varkey)



    except Exception as ex:

        msg = f"Unable to parse documentation in python file {filename!r}"

                                                                     

        if not ignore_errors:

            raise AnsibleParserError(f'{msg}.') from ex

        elif verbose:

            display.error(f'{msg}: {ex}.')



    return data





def read_docstring(filename, verbose=True, ignore_errors=True):

    



                                                                          

    if filename.endswith(C.YAML_DOC_EXTENSIONS):

        docstring = read_docstring_from_yaml_file(filename, verbose=verbose, ignore_errors=ignore_errors)

    elif filename.endswith(C.PYTHON_DOC_EXTENSIONS):

        docstring = read_docstring_from_python_file(filename, verbose=verbose, ignore_errors=ignore_errors)

    elif not ignore_errors:

        raise AnsibleError("Unknown documentation format: %s" % to_native(filename))



    if not docstring and not ignore_errors:

        raise AnsibleError("Unable to parse documentation for: %s" % to_native(filename))



                                                              

                                                                  

    docstring['seealso'] = None



    return docstring





def read_docstub(filename):

    



    in_documentation = False

    capturing = False

    indent_detection = ''

    doc_stub = []



    with open(filename, 'r') as t_module_data:

        for line in t_module_data:

            if in_documentation:

                                                                    

                if capturing and line.startswith(indent_detection):

                    doc_stub.append(line)



                elif capturing and not line.startswith(indent_detection):

                    break



                elif line.lstrip().startswith('short_description:'):

                    capturing = True

                                                                                                        

                                                    

                    indent_detection = ' ' * (len(line) - len(line.lstrip()) + 1)

                    doc_stub.append(line)



            elif line.startswith('DOCUMENTATION') and ('=' in line or ':' in line):

                in_documentation = True



    short_description = r''.join(doc_stub).strip().rstrip('.')

    data = yaml.load(_tags.Origin(path=str(filename)).tag(short_description), Loader=AnsibleLoader)



    return data

