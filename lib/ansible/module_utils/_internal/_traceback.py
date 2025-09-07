                                    

                                                                                                          



"""Internal utility code for supporting traceback reporting."""



from __future__ import annotations



import enum

import traceback



from . import _stack





class TracebackEvent(enum.Enum):

    



    ERROR = enum.auto()

    WARNING = enum.auto()

    DEPRECATED = enum.auto()

    DEPRECATED_VALUE = enum.auto()                      





def traceback_for() -> list[str]:

    

    return [value.name.lower() for value in TracebackEvent if is_traceback_enabled(value)]





def is_traceback_enabled(event: TracebackEvent) -> bool:

    

    return _is_traceback_enabled(event)





def maybe_capture_traceback(msg: str, event: TracebackEvent) -> str | None:

    

    _skip_stackwalk = True



    if not is_traceback_enabled(event):

        return None



    tb_lines = []



    if frame_info := _stack.caller_frame():

                                                                                         

        tb_lines.append('Traceback (most recent call last):\n')

        tb_lines.extend(traceback.format_stack(frame_info.frame))

        tb_lines.append(f'Message: {msg}\n')

    else:

        tb_lines.append('(frame not found)\n')                   



    return ''.join(tb_lines)





def maybe_extract_traceback(exception: BaseException, event: TracebackEvent) -> str | None:

    



    if not is_traceback_enabled(event):

        return None



                                                                                                   

    tb_lines = traceback.format_exception(type(exception), exception, exception.__traceback__)



    return ''.join(tb_lines)





_module_tracebacks_enabled_events: frozenset[TracebackEvent] | None = None

"""Cached enabled TracebackEvent values extracted from `_ansible_tracebacks_for` module arg."""





def _is_module_traceback_enabled(event: TracebackEvent) -> bool:

    

    global _module_tracebacks_enabled_events



    if _module_tracebacks_enabled_events is None:

        try:

                                                                                                                                      

                                                                                    

            from ..basic import _PARSED_MODULE_ARGS



            _module_tracebacks_enabled_events = frozenset(

                TracebackEvent[value.upper()] for value in _PARSED_MODULE_ARGS.get('_ansible_tracebacks_for', [])

            )                            

        except BaseException:

            return True                                                                                                               



    return event in _module_tracebacks_enabled_events





_is_traceback_enabled = _is_module_traceback_enabled

"""Callable to determine if tracebacks are enabled. Overridden on the controller by display. Use `is_traceback_enabled` instead of calling this directly."""

