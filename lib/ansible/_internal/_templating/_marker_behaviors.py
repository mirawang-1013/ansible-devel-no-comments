



from __future__ import annotations



import abc

import contextlib

import dataclasses

import itertools

import typing as t



from ansible.utils.display import Display



from ._jinja_common import Marker





class MarkerBehavior(metaclass=abc.ABCMeta):

    



    @abc.abstractmethod

    def handle_marker(self, value: Marker) -> t.Any:

        





class FailingMarkerBehavior(MarkerBehavior):

    



    def handle_marker(self, value: Marker) -> t.Any:

        value.trip()





                         

                                                                                                                                              

FAIL_ON_UNDEFINED: t.Final = FailingMarkerBehavior()                                        





@dataclasses.dataclass(kw_only=True, slots=True, frozen=True)

class _MarkerTracker:

    



    number: int

    value: Marker





class ReplacingMarkerBehavior(MarkerBehavior):

    



    def __init__(self) -> None:

        self._trackers: list[_MarkerTracker] = []



    def record_marker(self, value: Marker) -> t.Any:

        

        number = len(self._trackers) + 1



        self._trackers.append(_MarkerTracker(number=number, value=value))



        return number



    def emit_warnings(self) -> None:

        



        display = Display()

        grouped_templates = itertools.groupby(self._trackers, key=lambda tracker: tracker.value._marker_template_source)



        for template, items in grouped_templates:

            item_list = list(items)



            msg = f'Encountered {len(item_list)} template error{"s" if len(item_list) > 1 else ""}.'



            for item in item_list:

                msg += f'\nerror {item.number} - {item.value._as_message()}'



            display.warning(msg=msg, obj=template)



    @classmethod

    @contextlib.contextmanager

    def warning_context(cls) -> t.Generator[t.Self, None, None]:

        

        instance = cls()



        try:

            yield instance

        finally:

            instance.emit_warnings()



    def handle_marker(self, value: Marker) -> t.Any:

        number = self.record_marker(value)



        return f"<< error {number} - {value._as_message()} >>"





class RoutingMarkerBehavior(MarkerBehavior):

    



    def __init__(self, dispatch_table: dict[type[Marker], MarkerBehavior]) -> None:

        self._dispatch_table = dispatch_table



    def handle_marker(self, value: Marker) -> t.Any:

        behavior = self._dispatch_table.get(type(value), FAIL_ON_UNDEFINED)



        return behavior.handle_marker(value)

