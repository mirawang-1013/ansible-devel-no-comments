                                                

                                                                                            



from __future__ import annotations



import json

import os

import pathlib



from ansible.module_utils.facts.hardware import freebsd





def test_get_device_facts(monkeypatch):

    fixtures = pathlib.Path(__file__).parent / 'fixtures'

    dev_dir = (fixtures / 'devices').read_text().split()

    expected_dev_dir = json.load(open(fixtures / 'expected_devices', 'r'))



    monkeypatch.setattr(os.path, 'isdir', lambda x: True)

    monkeypatch.setattr(os, 'listdir', lambda x: dev_dir)



    freebsd_hardware = freebsd.FreeBSDHardware(None)

    facts = freebsd_hardware.get_device_facts()

    assert facts == expected_dev_dir

