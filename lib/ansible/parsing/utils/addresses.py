                                                        

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import re

from ansible.errors import AnsibleParserError, AnsibleError



                                                                             

                                          



numeric_range = r"""
    \[
        (?:[0-9]+:[0-9]+)               # numeric begin:end
        (?::[0-9]+)?                    # numeric :step (optional)
    \]
"""



hexadecimal_range = r"""
    \[
        (?:[0-9a-f]+:[0-9a-f]+)         # hexadecimal begin:end
        (?::[0-9]+)?                    # numeric :step (optional)
    \]
"""



alphanumeric_range = r"""
    \[
        (?:
            [a-z]:[a-z]|                # one-char alphabetic range
            [0-9]+:[0-9]+               # ...or a numeric one
        )
        (?::[0-9]+)?                    # numeric :step (optional)
    \]
"""



                                                                          

                                                                               

                                         



ipv6_component = r"""
    (?:
        [0-9a-f]{{1,4}}|                # 0..ffff
        {range}                         # or a numeric range
    )
""".format(range=hexadecimal_range)



ipv4_component = r"""
    (?:
        [01]?[0-9]{{1,2}}|              # 0..199
        2[0-4][0-9]|                    # 200..249
        25[0-5]|                        # 250..255
        {range}                         # or a numeric range
    )
""".format(range=numeric_range)



                                                                             

                                                                             

                                                                            

                                                                           



label = r"""
    (?:[\w]|{range})                    # Starts with an alphanumeric or a range
    (?:[\w_-]|{range})*                 # Then zero or more of the same or [_-]
    (?<![_-])                           # ...as long as it didn't end with [_-]
""".format(range=alphanumeric_range)



patterns = {

                                                                                

                                                       



    'bracketed_hostport': re.compile(

        r"""^
            \[(.+)\]                    # [host identifier]
            :([0-9]+)                   # :port number
            $
        """, re.X

    ),



                                                                             

                                                  



    'hostport': re.compile(

        r"""^
            ((?:                        # We want to match:
                [^:\[\]]                # (a non-range character
                |                       # ...or...
                \[[^\]]*\]              # a complete bracketed expression)
            )*)                         # repeated as many times as possible
            :([0-9]+)                   # followed by a port number
            $
        """, re.X

    ),



                                                                       



    'ipv4': re.compile(

        r"""^
            (?:{i4}\.){{3}}{i4}         # Three parts followed by dots plus one
            $
        """.format(i4=ipv4_component), re.X | re.I

    ),



                                                                       

     

                                                                              

                                                                              

                                                                              

                          

     

                                                                                

                                               



    'ipv6': re.compile(

        r"""^
            ((?:{0}:){{7}}{0}|          # uncompressed: 1:2:3:4:5:6:7:8
            (?:{0}:){{1,6}}:|           # compressed variants, which are all
            (?:{0}:)(?::{0}){{1,6}}|    # a::b for various lengths of a,b
            (?:{0}:){{2}}(?::{0}){{1,5}}|
            (?:{0}:){{3}}(?::{0}){{1,4}}|
            (?:{0}:){{4}}(?::{0}){{1,3}}|
            (?:{0}:){{5}}(?::{0}){{1,2}}|
            (?:{0}:){{6}}(?::{0})|      # ...all with 2 <= a+b <= 7
            :(?::{0}){{1,6}}|           # ::ffff(:ffff...)
            {0}?::|                     # ffff::, ::
                                        # ipv4-in-ipv6 variants
            (?:0:){{6}}(?:{0}\.){{3}}{0}|
            ::(?:ffff:)?(?:{0}\.){{3}}{0}|
            (?:0:){{5}}ffff:(?:{0}\.){{3}}{0})
            $
        """.format(ipv6_component), re.X | re.I

    ),



                                                                         

     

                                                                                

                                                                               

                                                                              

                                    

     

                                                                             

                                                                



    'hostname': re.compile(

        r"""^
            {label}                     # We must have at least one label
            (?:\.{label})*              # Followed by zero or more .labels
            $
        """.format(label=label), re.X | re.I | re.UNICODE

    ),



}





def parse_address(address, allow_ranges=False):

    



                                                            



    port = None

    for matching in ['bracketed_hostport', 'hostport']:

        m = patterns[matching].match(address)

        if m:

            (address, port) = m.groups()

            port = int(port)

            continue



                                                                             

                                                             



    host = None

    for matching in ['ipv4', 'ipv6', 'hostname']:

        m = patterns[matching].match(address)

        if m:

            host = address

            continue



                                                           

    if not host:

        raise AnsibleError("Not a valid network hostname: %s" % address)



                                                                          

                                                            

                                               

    if not allow_ranges and '[' in host:

        raise AnsibleParserError("Detected range in host but was asked to ignore ranges")



    return (host, port)

