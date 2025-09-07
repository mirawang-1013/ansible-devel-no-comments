                     



from __future__ import annotations



import os

import sys

import time



                             

throttledir, inventory_hostname, max_throttle = sys.argv[1:]

                               

max_throttle = int(max_throttle)

throttledir = os.path.expanduser(throttledir)

throttlefile = os.path.join(throttledir, inventory_hostname)

try:

                     

    with open(throttlefile, 'a'):

        os.utime(throttlefile, None)

                                          

    throttlelist = os.listdir(throttledir)

    print("tasks: %d/%d" % (len(throttlelist), max_throttle))

                                     

    if len(throttlelist) > max_throttle:

        print(throttlelist)

        raise ValueError("Too many concurrent tasks: %d/%d" % (len(throttlelist), max_throttle))

    time.sleep(1.5)

finally:

                                                       

    os.unlink(throttlefile)

    while True:

        if not os.path.exists(throttlefile):

            break

        time.sleep(0.1)

