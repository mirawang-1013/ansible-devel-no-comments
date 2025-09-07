



from __future__ import annotations



import os

import sys





def main():

    

    paths = sys.argv[1:] or sys.stdin.read().splitlines()



    for path in paths:

        print('%s: directory "%s/" is obsolete and should not contain any files' % (path, os.path.dirname(path)))





if __name__ == '__main__':

    main()

