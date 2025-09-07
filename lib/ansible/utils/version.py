                                                

                                                                                            



from __future__ import annotations



import re



from ansible.module_utils.compat.version import LooseVersion, Version





                               

                                                                                            

SEMVER_RE = re.compile(

    r"""
    ^
        (?P<major>0|[1-9]\d*)
        \.
        (?P<minor>0|[1-9]\d*)
        \.
        (?P<patch>0|[1-9]\d*)
        (?:
            -
            (?P<prerelease>
                (?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)
                (?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*
            )
        )?
        (?:
            \+
            (?P<buildmetadata>[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*)
        )?
    $
    """,

    flags=re.X

)





class _Alpha:

    

    def __init__(self, specifier):

        self.specifier = specifier



    def __repr__(self):

        return repr(self.specifier)



    def __eq__(self, other):

        if isinstance(other, _Alpha):

            return self.specifier == other.specifier

        elif isinstance(other, str):

            return self.specifier == other



        return False



    def __ne__(self, other):

        return not self.__eq__(other)



    def __lt__(self, other):

        if isinstance(other, _Alpha):

            return self.specifier < other.specifier

        elif isinstance(other, str):

            return self.specifier < other

        elif isinstance(other, _Numeric):

            return False



        raise ValueError



    def __le__(self, other):

        return self.__lt__(other) or self.__eq__(other)



    def __gt__(self, other):

        return not self.__le__(other)



    def __ge__(self, other):

        return not self.__lt__(other)





class _Numeric:

    

    def __init__(self, specifier):

        self.specifier = int(specifier)



    def __repr__(self):

        return repr(self.specifier)



    def __eq__(self, other):

        if isinstance(other, _Numeric):

            return self.specifier == other.specifier

        elif isinstance(other, int):

            return self.specifier == other



        return False



    def __ne__(self, other):

        return not self.__eq__(other)



    def __lt__(self, other):

        if isinstance(other, _Numeric):

            return self.specifier < other.specifier

        elif isinstance(other, int):

            return self.specifier < other

        elif isinstance(other, _Alpha):

            return True



        raise ValueError



    def __le__(self, other):

        return self.__lt__(other) or self.__eq__(other)



    def __gt__(self, other):

        return not self.__le__(other)



    def __ge__(self, other):

        return not self.__lt__(other)





class SemanticVersion(Version):

    



    version_re = SEMVER_RE



    def __init__(self, vstring=None):

        self.vstring = vstring

        self.major = None

        self.minor = None

        self.patch = None

        self.prerelease = ()

        self.buildmetadata = ()



        if vstring:

            self.parse(vstring)



    def __repr__(self):

        return 'SemanticVersion(%r)' % self.vstring



    @staticmethod

    def from_loose_version(loose_version):

        

        if not isinstance(loose_version, LooseVersion):

            raise ValueError("%r is not a LooseVersion" % loose_version)



        try:

            version = loose_version.version[:]

        except AttributeError:

            raise ValueError("%r is not a LooseVersion" % loose_version)



        extra_idx = 3

        for marker in ('-', '+'):

            try:

                idx = version.index(marker)

            except ValueError:

                continue

            else:

                if idx < extra_idx:

                    extra_idx = idx

        version = version[:extra_idx]



        if version and set(type(v) for v in version) != set((int,)):

            raise ValueError("Non integer values in %r" % loose_version)



                                                              

        extra = re.search('[+-].+$', loose_version.vstring)



        version = version + [0] * (3 - len(version))

        return SemanticVersion(

            '%s%s' % (

                '.'.join(str(v) for v in version),

                extra.group(0) if extra else ''

            )

        )



    def parse(self, vstring):

        match = SEMVER_RE.match(vstring)

        if not match:

            raise ValueError("invalid semantic version '%s'" % vstring)



        (major, minor, patch, prerelease, buildmetadata) = match.group(1, 2, 3, 4, 5)

        self.vstring = vstring

        self.major = int(major)

        self.minor = int(minor)

        self.patch = int(patch)



        if prerelease:

            self.prerelease = tuple(_Numeric(x) if x.isdigit() else _Alpha(x) for x in prerelease.split('.'))

        if buildmetadata:

            self.buildmetadata = tuple(_Numeric(x) if x.isdigit() else _Alpha(x) for x in buildmetadata.split('.'))



    @property

    def core(self):

        return self.major, self.minor, self.patch



    @property

    def is_prerelease(self):

        return bool(self.prerelease)



    @property

    def is_stable(self):

                                                                                                 

                                                         

                                         

        return not (self.major == 0 or self.is_prerelease)



    def _cmp(self, other):

        if isinstance(other, str):

            other = SemanticVersion(other)



        if self.core != other.core:

                                               

                                                         

            if self.core < other.core:

                return -1

            else:

                return 1



        if not any((self.prerelease, other.prerelease)):

            return 0



        if self.prerelease and not other.prerelease:

            return -1

        elif not self.prerelease and other.prerelease:

            return 1

        else:

            if self.prerelease < other.prerelease:

                return -1

            elif self.prerelease > other.prerelease:

                return 1



                                                                            

                                          

                                                   



                                                         

        return 0



                                                                  

                                                                     

              

    def __eq__(self, other):

        return self._cmp(other) == 0



    def __ne__(self, other):

        return not self.__eq__(other)



    def __lt__(self, other):

        return self._cmp(other) < 0



    def __le__(self, other):

        return self._cmp(other) <= 0



    def __gt__(self, other):

        return self._cmp(other) > 0



    def __ge__(self, other):

        return self._cmp(other) >= 0

