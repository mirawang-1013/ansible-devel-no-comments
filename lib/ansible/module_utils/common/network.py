                                

                                                                                                          



                                                          



from __future__ import annotations



import re



                 

from builtins import zip                                 



from struct import pack

from socket import inet_ntoa





VALID_MASKS = [2**8 - 2**i for i in range(0, 9)]





def is_netmask(val):

    parts = str(val).split('.')

    if not len(parts) == 4:

        return False

    for part in parts:

        try:

            if int(part) not in VALID_MASKS:

                raise ValueError

        except ValueError:

            return False

    return True





def is_masklen(val):

    try:

        return 0 <= int(val) <= 32

    except ValueError:

        return False





def to_netmask(val):

    

    if not is_masklen(val):

        raise ValueError('invalid value for masklen')



    bits = 0

    for i in range(32 - int(val), 32):

        bits |= (1 << i)



    return inet_ntoa(pack('>I', bits))





def to_masklen(val):

    

    if not is_netmask(val):

        raise ValueError('invalid value for netmask: %s' % val)



    bits = list()

    for x in val.split('.'):

        octet = bin(int(x)).count('1')

        bits.append(octet)



    return sum(bits)





def to_subnet(addr, mask, dotted_notation=False):

    

    try:

        if not is_masklen(mask):

            raise ValueError

        cidr = int(mask)

        mask = to_netmask(mask)

    except ValueError:

        cidr = to_masklen(mask)



    addr = addr.split('.')

    mask = mask.split('.')



    network = list()

    for s_addr, s_mask in zip(addr, mask):

        network.append(str(int(s_addr) & int(s_mask)))



    if dotted_notation:

        return '%s %s' % ('.'.join(network), to_netmask(cidr))

    return '%s/%s' % ('.'.join(network), cidr)





def to_ipv6_subnet(addr):

    



                                            



                                           

    ipv6_prefix = addr.split('::')[0]



                                                             

    found_groups = []

    for group in ipv6_prefix.split(':'):

        found_groups.append(group)

        if len(found_groups) == 4:

            break

    if len(found_groups) < 4:

        found_groups.append('::')



                                       

    network_addr = ''

    for group in found_groups:

        if group != '::':

            network_addr += str(group)

        network_addr += str(':')



                                         

    if not network_addr.endswith('::'):

        network_addr += str(':')

    return network_addr





def to_ipv6_network(addr):

    



                                           

    ipv6_prefix = addr.split('::')[0]



                                                              

    found_groups = []

    for group in ipv6_prefix.split(':'):

        found_groups.append(group)

        if len(found_groups) == 3:

            break

    if len(found_groups) < 3:

        found_groups.append('::')



                                       

    network_addr = ''

    for group in found_groups:

        if group != '::':

            network_addr += str(group)

        network_addr += str(':')



                                         

    if not network_addr.endswith('::'):

        network_addr += str(':')

    return network_addr





def to_bits(val):

    

    bits = ''

    for octet in val.split('.'):

        bits += bin(int(octet))[2:].zfill(8)

    return bits





def is_mac(mac_address):

    

    mac_addr_regex = re.compile('[0-9a-f]{2}([-:])[0-9a-f]{2}(\\1[0-9a-f]{2}){4}$')

    return bool(mac_addr_regex.match(mac_address.lower()))

