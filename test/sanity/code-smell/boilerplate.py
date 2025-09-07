from __future__ import annotations



import ast

import sys





def main():

    for path in sys.argv[1:] or sys.stdin.read().splitlines():

        with open(path, 'rb') as path_fd:

            lines = path_fd.read().splitlines()



        missing = True

        if not lines:

                                                                               

            missing = False



        invalid_future = []



        for text in lines:

            if text in (

                b'from __future__ import annotations',

                b'from __future__ import annotations as _annotations',

                b'from __future__ import annotations  # pragma: nocover',

            ):

                missing = False

                break



            if text.strip().startswith(b'from __future__ ') or text.strip().startswith(b'__metaclass__ '):

                invalid_future.append(text.decode())



        if missing:

            with open(path) as file:

                contents = file.read()



                                           

            try:

                node = ast.parse(contents)



                                                                                                 

                                                                                  

                if all(isinstance(statement, ast.Assign) for statement in node.body):

                    missing = False

            except Exception:                                

                pass                                                  



        if missing:

            print('%s: missing: from __future__ import annotations' % path)



        for text in invalid_future:

            print('%s: invalid: %s' % (path, text))





if __name__ == '__main__':

    main()

