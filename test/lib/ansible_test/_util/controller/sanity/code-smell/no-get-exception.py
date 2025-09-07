



from __future__ import annotations



import re

import sys





def main():

    

    basic_allow_once = True



    for path in sys.argv[1:] or sys.stdin.read().splitlines():

        with open(path, 'r', encoding='utf-8') as path_fd:

            for line, text in enumerate(path_fd.readlines()):

                match = re.search(r'([^a-zA-Z0-9_]get_exception[^a-zA-Z0-9_])', text)



                if match:

                    if path == 'lib/ansible/module_utils/basic.py' and basic_allow_once:

                                                                                                                                 

                        basic_allow_once = False

                        continue



                    print('%s:%d:%d: do not use `get_exception`' % (

                        path, line + 1, match.start(1) + 1))





if __name__ == '__main__':

    main()

