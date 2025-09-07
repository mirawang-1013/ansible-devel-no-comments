



from __future__ import annotations



import io

import json

import os

import typing as t



from .encoding import (

    ENCODING,

    to_bytes,

    to_text,

)





def read_json_file(path: str) -> t.Any:

    

    return json.loads(read_text_file(path))





def read_text_file(path: str) -> str:

    

    return to_text(read_binary_file(path))





def read_binary_file(path: str) -> bytes:

    

    with open_binary_file(path) as file_obj:

        return file_obj.read()





def make_dirs(path: str) -> None:

    

    os.makedirs(to_bytes(path), exist_ok=True)





def write_json_file(

    path: str,

    content: t.Any,

    create_directories: bool = False,

    formatted: bool = True,

    encoder: t.Optional[t.Type[json.JSONEncoder]] = None,

) -> str:

    

    text_content = json.dumps(content,

                              sort_keys=formatted,

                              indent=4 if formatted else None,

                              separators=(', ', ': ') if formatted else (',', ':'),

                              cls=encoder,

                              ) + '\n'



    write_text_file(path, text_content, create_directories=create_directories)



    return text_content





def write_text_file(path: str, content: str, create_directories: bool = False) -> None:

    

    if create_directories:

        make_dirs(os.path.dirname(path))



    with open_binary_file(path, 'wb') as file_obj:

        file_obj.write(to_bytes(content))





def open_text_file(path: str, mode: str = 'r') -> t.IO[str]:

    

    if 'b' in mode:

        raise Exception('mode cannot include "b" for text files: %s' % mode)



    return io.open(to_bytes(path), mode, encoding=ENCODING)                                       





def open_binary_file(path: str, mode: str = 'rb') -> t.IO[bytes]:

    

    if 'b' not in mode:

        raise Exception('mode must include "b" for binary files: %s' % mode)



    return io.open(to_bytes(path), mode)                                       





class SortedSetEncoder(json.JSONEncoder):

    



    def default(self, o: t.Any) -> t.Any:

        

        if isinstance(o, set):

            return sorted(o)



        return json.JSONEncoder.default(self, o)

