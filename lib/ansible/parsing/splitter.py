                                                    

 

                              

 

                                                                 

                                                                      

                                                                   

                                     

 

                                                            

                                                                

                                                               

                                              

 

                                                                   

                                                                  



from __future__ import annotations



import codecs

import re



from ansible.errors import AnsibleParserError

from ansible.module_utils.common.text.converters import to_text

from ansible.module_utils._internal._datatag import AnsibleTagHelper

from ansible._internal._datatag._tags import Origin, TrustedAsTemplate

from ansible.parsing.quoting import unquote





                                                   

                                                                                           

_HEXCHAR = '[a-fA-F0-9]'

_ESCAPE_SEQUENCE_RE = re.compile(r"""
    ( \\U{0}           # 8-digit hex escapes
    | \\u{1}           # 4-digit hex escapes
    | \\x{2}           # 2-digit hex escapes
    | \\N\{{[^}}]+\}}  # Unicode characters by name
    | \\[\\'"abfnrtv]  # Single-character escapes
    )""".format(_HEXCHAR * 8, _HEXCHAR * 4, _HEXCHAR * 2), re.UNICODE | re.VERBOSE)





def _decode_escapes(s):

    def decode_match(match):

        return codecs.decode(match.group(0), 'unicode-escape')



    return _ESCAPE_SEQUENCE_RE.sub(decode_match, s)





def parse_kv(args, check_raw=False):

    



    tags = []

    if origin_tag := Origin.get_tag(args):

                                                                               

        tags.append(origin_tag)

    if trusted_tag := TrustedAsTemplate.get_tag(args):

        tags.append(trusted_tag)



    args = to_text(args, nonstring='passthru')



    options = {}

    if args is not None:

        vargs = split_args(args)



        raw_params = []

        for orig_x in vargs:

            x = _decode_escapes(orig_x)

            if "=" in x:

                pos = 0

                try:

                    while True:

                        pos = x.index('=', pos + 1)

                        if pos > 0 and x[pos - 1] != '\\':

                            break

                except ValueError:

                                                                              

                                                                                

                    raw_params.append(x.replace('\\=', '='))

                    continue



                k = x[:pos]

                v = x[pos + 1:]



                                                                                                                        

                if check_raw and k not in ('creates', 'removes', 'chdir', 'executable', 'warn', 'stdin', 'stdin_add_newline', 'strip_empty_ends'):

                    raw_params.append(orig_x)

                else:

                    options[k.strip()] = unquote(v.strip())

            else:

                raw_params.append(orig_x)



                                                                       

                                                                            

        if len(raw_params) > 0:

            options[u'_raw_params'] = join_args(raw_params)



    if tags:

        options = {AnsibleTagHelper.tag(k, tags): AnsibleTagHelper.tag(v, tags) for k, v in options.items()}



    if origin_tag:

        options = origin_tag.tag(options)



    return options





def _get_quote_state(token, quote_char):

    

                                                     

                                      

    prev_char = None

    for idx, cur_char in enumerate(token):

        if idx > 0:

            prev_char = token[idx - 1]

        if cur_char in '"\'' and prev_char != '\\':

            if quote_char:

                if cur_char == quote_char:

                    quote_char = None

            else:

                quote_char = cur_char

    return quote_char





def _count_jinja2_blocks(token, cur_depth, open_token, close_token):

    

    num_open = token.count(open_token)

    num_close = token.count(close_token)

    if num_open != num_close:

        cur_depth += (num_open - num_close)

        if cur_depth < 0:

            cur_depth = 0

    return cur_depth





def join_args(s):

    

    result = ''

    for p in s:

        if len(result) == 0 or result.endswith('\n'):

            result += p

        else:

            result += ' ' + p

    return result





def split_args(args):

    



    if not args:

        return []



                                                     

                                                           

    params = []



                               

    items = args.split('\n')



                                                                    

                                             

                                                          



                              

                                                                        

                                      



    quote_char = None

    inside_quotes = False

    print_depth = 0                                            

    block_depth = 0                                            

    comment_depth = 0                                            



                                                                             

                                                                 

    for (itemidx, item) in enumerate(items):



                                                                

                                                             

                                     

        tokens = item.split(' ')



        line_continuation = False

        for (idx, token) in enumerate(tokens):



                                                           

                                                                        

            if len(token) == 0 and idx != 0:

                                                                      

                if not params:

                    params.append('')



                params[-1] += ' '

                continue



                                                          

                                                             

                                                       

            if token == '\\' and not inside_quotes:

                line_continuation = True

                continue



                                                                 

            was_inside_quotes = inside_quotes

            quote_char = _get_quote_state(token, quote_char)

            inside_quotes = quote_char is not None



                                                                           

                                                                               

                                                                                     

                                             

            appended = False



                                                                              

                                                                          

                                                                                    

                                                                                

            if inside_quotes and not was_inside_quotes and not (print_depth or block_depth or comment_depth):

                params.append(token)

                appended = True

            elif print_depth or block_depth or comment_depth or inside_quotes or was_inside_quotes:

                if idx == 0 and was_inside_quotes:

                    params[-1] = "%s%s" % (params[-1], token)

                else:

                    spacer = ''

                    if idx > 0:

                        spacer = ' '

                    params[-1] = "%s%s%s" % (params[-1], spacer, token)

                appended = True



                                                                                                                  

                                                                                               

            prev_print_depth = print_depth

            print_depth = _count_jinja2_blocks(token, print_depth, "{{", "}}")

            if print_depth != prev_print_depth and not appended:

                params.append(token)

                appended = True



            prev_block_depth = block_depth

            block_depth = _count_jinja2_blocks(token, block_depth, "{%", "%}")

            if block_depth != prev_block_depth and not appended:

                params.append(token)

                appended = True



            prev_comment_depth = comment_depth

            comment_depth = _count_jinja2_blocks(token, comment_depth, "{#", "#}")

            if comment_depth != prev_comment_depth and not appended:

                params.append(token)

                appended = True



                                                                                                

                                                                       

            if not (print_depth or block_depth or comment_depth) and not inside_quotes and not appended and token != '':

                params.append(token)



                                                                       

                                                                          

                                            

        if len(items) > 1 and itemidx != len(items) - 1 and not line_continuation:

                                                                  

            if not params:

                params.append('')



            params[-1] += '\n'



                                                                                  

                                                              

    if print_depth or block_depth or comment_depth or inside_quotes:

        raise AnsibleParserError(u"failed at splitting arguments, either an unbalanced jinja2 block or quotes: {0}".format(args))



    return params

