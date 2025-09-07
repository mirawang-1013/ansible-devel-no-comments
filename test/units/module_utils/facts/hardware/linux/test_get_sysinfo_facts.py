                                                

                                                                                            



from __future__ import annotations



import os

import pathlib



from ansible.module_utils.facts.hardware import linux





def test_get_sysinfo_facts(monkeypatch):

    fixtures = pathlib.Path(__file__).parent / 'fixtures'

    sysinfo = (fixtures / 'sysinfo').read_text()



    monkeypatch.setattr(os.path, 'exists', lambda x: True)

    monkeypatch.setattr(linux, 'get_file_content', lambda x: sysinfo)



    lh = linux.LinuxHardware(None)

    facts = lh.get_sysinfo_facts()

    expected = {

        'system_vendor': 'IBM',

        'product_version': 'NA',

        'product_name': '8561',

        'product_serial': 'AB1CD',

        'product_uuid': 'NA',

    }

    assert facts == expected

