



from __future__ import annotations



import sys



ENCODING = 'utf-8'

ERRORS = 'replace'





def main():

    

    for path in sys.argv[1:] or sys.stdin.read().splitlines():

        compile_source(path)





def compile_source(path):

    

    with open(path, 'rb') as source_fd:

        source = source_fd.read()



    try:

        compile(source, path, 'exec', dont_inherit=True)

    except SyntaxError as ex:

        extype, message, lineno, offset = type(ex), ex.text, ex.lineno, ex.offset

    except BaseException as ex:                                

        extype, message, lineno, offset = type(ex), str(ex), 0, 0

    else:

        return



    result = "%s:%d:%d: %s: %s" % (path, lineno, offset, extype.__name__, safe_message(message))



    print(result)





def safe_message(value):

    

    if isinstance(value, str):

        value = value.encode(ENCODING, ERRORS)



    value = value.decode(ENCODING, ERRORS)

    value = value.strip().splitlines()[0].strip()



    return value





if __name__ == '__main__':

    main()

