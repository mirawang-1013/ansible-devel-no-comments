                                                 

                             

                                                                                            

from __future__ import annotations



DOCUMENTATION = """
    name: sequence
    author: Jayson Vantuyl (!UNKNOWN) <jayson@aggressive.ly>
    version_added: "1.0"
    short_description: generate a list based on a number sequence
    description:
      - generates a sequence of items. You can specify a start value, an end value, an optional "stride" value that specifies the number of steps
        to increment the sequence, and an optional printf-style format string.
      - 'Arguments can be specified as key=value pair strings or as a shortcut form of the arguments string is also accepted: [start-]end[/stride][:format].'
      - 'Numerical values can be specified in decimal, hexadecimal (0x3f8) or octal (0600).'
      - Starting at version 1.9.2, negative strides are allowed.
      - Generated items are strings. Use Jinja2 filters to convert items to preferred type, e.g. C({{ 1 + item|int }}).
      - See also Jinja2 C(range) filter as an alternative.
    options:
      start:
        description: number at which to start the sequence
        default: 1
        type: integer
      end:
        description: number at which to end the sequence, dont use this with count
        type: integer
      count:
        description: number of elements in the sequence, this is not to be used with end
        type: integer
      stride:
        description: increments between sequence numbers, the default is 1 unless the end is less than the start, then it is -1.
        type: integer
        default: 1
      format:
        description: return a string with the generated number formatted in
        default: "%d"
"""



EXAMPLES = """
- name: create some test users
  ansible.builtin.user:
    name: "{{ item }}"
    state: present
    groups: "evens"
  with_sequence: start=0 end=32 format=testuser%02x

- name: create a series of directories with even numbers for some reason
  ansible.builtin.file:
    dest: "/var/stuff/{{ item }}"
    state: directory
  with_sequence: start=4 end=16 stride=2

- name: a simpler way to use the sequence plugin create 4 groups
  ansible.builtin.group:
    name: "group{{ item }}"
    state: present
  with_sequence: count=4

- name: the final countdown
  ansible.builtin.debug:
    msg: "{{item}} seconds to detonation"
  with_sequence: start=10 end=0 stride=-1

- name: Use of variable
  ansible.builtin.debug:
    msg: "{{ item }}"
  with_sequence: start=1 end="{{ end_at }}"
  vars:
    - end_at: 10
"""



RETURN = """
  _list:
    description:
      - A list containing generated sequence of items
    type: list
    elements: str
"""



from re import compile as re_compile, IGNORECASE



from ansible.errors import AnsibleError

from ansible.parsing.splitter import parse_kv

from ansible.plugins.lookup import LookupBase





                 

NUM = "(0?x?[0-9a-f]+)"

SHORTCUT = re_compile(

    "^(" +                 

    NUM +                         

    "-)?" +

    NUM +                       

    "(/" +                 

    NUM +                          

    ")?" +

    "(:(.+))?$",                                   

    IGNORECASE

)

FIELDS = frozenset(('start', 'end', 'stride', 'count', 'format'))





class LookupModule(LookupBase):

    



    def parse_kv_args(self, args):

        

        for arg in FIELDS:

            value = args.pop(arg, None)

            if value is not None:

                self.set_option(arg, value)

        if args:

            raise AnsibleError(

                "unrecognized arguments to with_sequence: %s"

                % list(args.keys())

            )



    def parse_simple_args(self, term):

        

        match = SHORTCUT.match(term)

        if not match:

            return False



        dummy, start, end, dummy, stride, dummy, format = match.groups()



        for key in FIELDS:

            value = locals().get(key, None)

            if value is not None:

                self.set_option(key, value)



        return True



    def set_fields(self):

        for f in FIELDS:

            setattr(self, f, self.get_option(f))



    def sanity_check(self):

        

        if self.count is None and self.end is None:

            raise AnsibleError("must specify count or end in with_sequence")

        elif self.count is not None and self.end is not None:

            raise AnsibleError("can't specify both count and end in with_sequence")

        elif self.count is not None:

                                  

            if self.count != 0:

                self.end = self.start + self.count * self.stride - 1

            else:

                return False

        if self.stride > 0 and self.end < self.start:

            raise AnsibleError("to count backwards make stride negative")

        if self.stride < 0 and self.end > self.start:

            raise AnsibleError("to count forward don't make stride negative")

        if self.stride == 0:

            return False

        if self.format.count('%') != 1:

            raise AnsibleError("bad formatting string: %s" % self.format)



        return True



    def generate_sequence(self):

        if self.stride >= 0:

            adjust = 1

        else:

            adjust = -1

        numbers = range(self.start, self.end + adjust, self.stride)



        for i in numbers:

            try:

                formatted = self.format % i

                yield formatted

            except (ValueError, TypeError):

                raise AnsibleError(

                    "problem formatting %r with %r" % (i, self.format)

                )



    def run(self, terms, variables=None, **kwargs):

        results = []



        if kwargs and not terms:

                                                                                                                  

            terms = ['']



        for term in terms:

            try:

                                     

                self.set_options(direct=kwargs)

                try:

                    if not self.parse_simple_args(term):

                        self.parse_kv_args(parse_kv(term))

                except AnsibleError:

                    raise

                except Exception as e:

                    raise AnsibleError("unknown error parsing with_sequence arguments: %r. Error was: %s" % (term, e))



                self.set_fields()

                if self.sanity_check():

                    results.extend(self.generate_sequence())



            except AnsibleError:

                raise

            except Exception as e:

                raise AnsibleError(

                    "unknown error generating sequence: %s" % e

                )



        return results

