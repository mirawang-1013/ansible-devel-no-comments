                                                          

 

                                                           

                                       

 

                                                                                          

 



"""Provides classes to represent module version numbers (one class for
each style of version numbering).  There are currently two such classes
implemented: StrictVersion and LooseVersion.

Every version number class implements the following interface:
  * the 'parse' method takes a string and parses it to some internal
    representation; if the string is an invalid version number,
    'parse' raises a ValueError exception
  * the class constructor takes an optional string argument which,
    if supplied, is passed to 'parse'
  * __str__ reconstructs the string that was passed to 'parse' (or
    an equivalent string -- ie. one that will generate an equivalent
    version number instance)
  * __repr__ generates Python code to recreate the version number instance
  * _cmp compares the current instance with either another instance
    of the same class or a string (which will be parsed to an instance
    of the same class, thus must follow the same rules)
"""



from __future__ import annotations



import re



try:

    RE_FLAGS = re.VERBOSE | re.ASCII                              

except AttributeError:

    RE_FLAGS = re.VERBOSE





class Version:

    



    def __init__(self, vstring=None):

        if vstring:

            self.parse(vstring)



    def __repr__(self):

        return "%s ('%s')" % (self.__class__.__name__, str(self))



    def __eq__(self, other):

        c = self._cmp(other)

        if c is NotImplemented:

            return c

        return c == 0



    def __lt__(self, other):

        c = self._cmp(other)

        if c is NotImplemented:

            return c

        return c < 0



    def __le__(self, other):

        c = self._cmp(other)

        if c is NotImplemented:

            return c

        return c <= 0



    def __gt__(self, other):

        c = self._cmp(other)

        if c is NotImplemented:

            return c

        return c > 0



    def __ge__(self, other):

        c = self._cmp(other)

        if c is NotImplemented:

            return c

        return c >= 0





                                                             

                                                               

                                   

                                                               

                                                       

                                                                    

                                                                   

                                                        

                                                                         

                                                                           

                                                         

                                     

                                                                  

                                                                  

                                                        





class StrictVersion(Version):

    



    version_re = re.compile(r'^(\d+) \. (\d+) (\. (\d+))? ([ab](\d+))?$',

                            RE_FLAGS)



    def parse(self, vstring):

        match = self.version_re.match(vstring)

        if not match:

            raise ValueError("invalid version number '%s'" % vstring)



        (major, minor, patch, prerelease, prerelease_num) =
            match.group(1, 2, 4, 5, 6)



        if patch:

            self.version = tuple(map(int, [major, minor, patch]))

        else:

            self.version = tuple(map(int, [major, minor])) + (0,)



        if prerelease:

            self.prerelease = (prerelease[0], int(prerelease_num))

        else:

            self.prerelease = None



    def __str__(self):

        if self.version[2] == 0:

            vstring = '.'.join(map(str, self.version[0:2]))

        else:

            vstring = '.'.join(map(str, self.version))



        if self.prerelease:

            vstring = vstring + self.prerelease[0] + str(self.prerelease[1])



        return vstring



    def _cmp(self, other):

        if isinstance(other, str):

            other = StrictVersion(other)

        elif not isinstance(other, StrictVersion):

            return NotImplemented



        if self.version != other.version:

                                          

                                             

            if self.version < other.version:

                return -1

            else:

                return 1



                                    

                                                       

                                                                      

                                                                           

                                                          



        if (not self.prerelease and not other.prerelease):

            return 0

        elif (self.prerelease and not other.prerelease):

            return -1

        elif (not self.prerelease and other.prerelease):

            return 1

        elif (self.prerelease and other.prerelease):

            if self.prerelease == other.prerelease:

                return 0

            elif self.prerelease < other.prerelease:

                return -1

            else:

                return 1

        else:

            raise AssertionError("never get here")



                         



                                    

                                                                       

                                                                   

                                            

                                                                      

                               

                                                             

 

                                                                       

                                                                       

                                                                   

                                                                       

                                                                        

                                                                       

                                                                  

                                                                       

                                      

                                        

                                             

                                                          

                                                                        

                                                             

 

                                                               

                                                                       

                                                                 

                                                                      

                                                               

                                                                    

 

                                                                      

                                                               

                                                                       

                                       

 

                                                               

                                                                    

                                                                       

                                                                    

                                                                 

                                                                        

                                                                  

                                                                

                                                                       

                                 

 

                                                                       

                                                                      

                                                                     

                                                               

                                                                      

                                                                       

                                                                     

                                               

 

                                                             

                                                                        

                                                                     

                                                                 

                                                                     

                                                                       

                                                                         

                                                                      





class LooseVersion(Version):

    



    component_re = re.compile(r'(\d+ | [a-z]+ | \.)', re.VERBOSE)



    def __init__(self, vstring=None):

        if vstring:

            self.parse(vstring)



    def parse(self, vstring):

                                                                        

                                                                      

                        

        self.vstring = vstring

        components = [x for x in self.component_re.split(vstring) if x and x != '.']

        for i, obj in enumerate(components):

            try:

                components[i] = int(obj)

            except ValueError:

                pass



        self.version = components



    def __str__(self):

        return self.vstring



    def __repr__(self):

        return "LooseVersion ('%s')" % str(self)



    def _cmp(self, other):

        if isinstance(other, str):

            other = LooseVersion(other)

        elif not isinstance(other, LooseVersion):

            return NotImplemented



        if self.version == other.version:

            return 0

        if self.version < other.version:

            return -1

        if self.version > other.version:

            return 1



                        

