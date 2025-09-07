from __future__ import annotations



import pathlib



from ansible._internal._templating._utils import Omit

from ansible.parsing.dataloader import DataLoader

from ansible.template import Templar, trust_as_template





def test_no_finalize_marker_passthru(tmp_path: pathlib.Path) -> None:

    

    template_path = tmp_path / 'template.txt'

    template_path.write_text("{{ bogusvar }}")



    templar = Templar(loader=DataLoader(), variables=dict(template_path=str(template_path)))



    assert templar.template(trust_as_template('{{ lookup("template", template_path) | default("pass") }}')) == "pass"





def test_no_finalize_omit_passthru(tmp_path: pathlib.Path) -> None:

    

    template_path = tmp_path / 'template.txt'

    template_path.write_text("{{ omitted }}")



    data = dict(omitted=trust_as_template("{{ omit }}"), template_path=str(template_path))



                                                                                                                                                     

                                                                                                                                

    res = Templar(loader=DataLoader(), variables=data).template(trust_as_template("{{ lookup('template', template_path) | type_debug }}"))



    assert res == type(Omit).__name__

