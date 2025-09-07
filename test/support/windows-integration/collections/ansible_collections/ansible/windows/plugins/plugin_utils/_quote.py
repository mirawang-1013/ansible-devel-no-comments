                                    

                                                                                            



"""Quoting helpers for Windows

This contains code to help with quoting values for use in the variable Windows
shell. Right now it should only be used in ansible.windows as the interface is
not final and could be subject to change.
"""



                                  

                                                                                     

                                                                                                       

                                                                                  

                                                        



from __future__ import annotations



import re





_UNSAFE_C = re.compile(u'[\\s\t"]')

_UNSAFE_CMD = re.compile(u'[\\s\\(\\)\\^\\|%!"<>&]')



                                                                                             

                                                                                                                                                               

                                                                                                                                                             

_UNSAFE_PWSH = re.compile(u"(['\u2018\u2019\u201a\u201b])")





def quote_c(s):                      

    

                                                                                                                                      

    if not s:

        return u'""'



    if not _UNSAFE_C.search(s):

        return s



                                                         

    s = s.replace('"', '\\"')



                                                                                    

    s = re.sub(r'(\\+)\\"', r'\1\1\"', s)



                                                                                  

    s = re.sub(r'(\\+)$', r'\1\1', s)



                                                                                                   

    return u'"{0}"'.format(s)





def quote_cmd(s):                      

    

                                                                                                                                                                 

    if not s:

        return u'""'



    if not _UNSAFE_CMD.search(s):

        return s



                                                                                                                

                                                                                                                    

                                    

                                                                                        

    for c in u'^()%!"<>&|':                                                       

        if c in s:

                                                                                                              

            s = s.replace(c, (u"\\^" if c == u'"' else u"^") + c)



    return u'^"{0}^"'.format(s)





def quote_pwsh(s):                      

    

                                                                                                                                

    if not s:

        return u"''"



                                                                                                                    

                                                                                                                    

    return u"'{0}'".format(_UNSAFE_PWSH.sub(u'\\1\\1', s))

