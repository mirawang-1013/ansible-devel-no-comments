                                                          

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import json



from ansible.utils.display import Display



Display().deprecated(f'{__name__!r} is deprecated.', version='2.23', help_text='Call `json.dumps` directly instead.')





def jsonify(result, format=False):

    



    if result is None:

        return "{}"



    indent = None

    if format:

        indent = 4



    try:

        return json.dumps(result, sort_keys=True, indent=indent, ensure_ascii=False)

    except UnicodeDecodeError:

        return json.dumps(result, sort_keys=True, indent=indent)

