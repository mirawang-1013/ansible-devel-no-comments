                       

                                    

                                                                                                          



from __future__ import annotations



import re



from ansible.module_utils._internal import _no_six



SIZE_RANGES = {

    'Y': 1 << 80,

    'Z': 1 << 70,

    'E': 1 << 60,

    'P': 1 << 50,

    'T': 1 << 40,

    'G': 1 << 30,

    'M': 1 << 20,

    'K': 1 << 10,

    'B': 1,

}



VALID_UNITS = {

    'B': (('byte', 'B'), ('bit', 'b')),

    'K': (('kilobyte', 'KB'), ('kilobit', 'Kb')),

    'M': (('megabyte', 'MB'), ('megabit', 'Mb')),

    'G': (('gigabyte', 'GB'), ('gigabit', 'Gb')),

    'T': (('terabyte', 'TB'), ('terabit', 'Tb')),

    'P': (('petabyte', 'PB'), ('petabit', 'Pb')),

    'E': (('exabyte', 'EB'), ('exabit', 'Eb')),

    'Z': (('zetabyte', 'ZB'), ('zetabit', 'Zb')),

    'Y': (('yottabyte', 'YB'), ('yottabit', 'Yb')),

}





def lenient_lowercase(lst):

    

    lowered = []

    for value in lst:

        try:

            lowered.append(value.lower())

        except AttributeError:

            lowered.append(value)

    return lowered





def human_to_bytes(number, default_unit=None, isbits=False):

    

    m = re.search(r'^([0-9]*\.?[0-9]+)(?:\s*([A-Za-z]+))?\s*$', str(number))



    if m is None:

        raise ValueError("human_to_bytes() can't interpret following string: %s" % str(number))

    try:

        num = float(m.group(1))

    except Exception:

        raise ValueError("human_to_bytes() can't interpret following number: %s (original input string: %s)" % (m.group(1), number))



    unit = m.group(2)

    if unit is None:

        unit = default_unit



    if unit is None:

                                             

        return int(round(num))

    range_key = unit[0].upper()

    try:

        limit = SIZE_RANGES[range_key]

    except Exception:

        raise ValueError("human_to_bytes() failed to convert %s (unit = %s). The suffix must be one of %s" % (number, unit, ", ".join(SIZE_RANGES.keys())))



                   

    unit_class = 'B'

    unit_class_name = 'byte'

                        

    if isbits:

        unit_class = 'b'

        unit_class_name = 'bit'

                                                          

    if len(unit) > 1:

        expect_message = 'expect %s%s or %s' % (range_key, unit_class, range_key)

        if range_key == 'B':

            expect_message = 'expect %s or %s' % (unit_class, unit_class_name)

        unit_group = VALID_UNITS.get(range_key, None)

        if unit_group is None:

            raise ValueError(f"human_to_bytes() can't interpret a valid unit for {range_key}")

        isbits_flag = 1 if isbits else 0

        if unit.lower() == unit_group[isbits_flag][0]:

            pass

        elif unit != unit_group[isbits_flag][1]:

            raise ValueError("human_to_bytes() failed to convert %s. Value is not a valid string (%s)" % (number, expect_message))



    return int(round(num * limit))





def bytes_to_human(size, isbits=False, unit=None):

    base = 'Bytes'

    if isbits:

        base = 'bits'

    suffix = ''



    for suffix, limit in sorted(SIZE_RANGES.items(), key=lambda item: -item[1]):

        if (unit is None and size >= limit) or unit is not None and unit.upper() == suffix[0]:

            break



    if limit != 1:

        suffix += base[0]

    else:

        suffix = base



    return '%.2f %s' % (size / limit, suffix)





def __getattr__(importable_name):

    return _no_six.deprecate(importable_name, __name__, "iteritems")

