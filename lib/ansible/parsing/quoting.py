                                                    

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations





def is_quoted(data):

    return len(data) > 1 and data[0] == data[-1] and data[0] in ('"', "'") and data[-2] != '\\'





def unquote(data):

    

    if is_quoted(data):

        return data[1:-1]

    return data

