



from __future__ import annotations



import collections.abc as c

import os

import typing as t



from .....io import (

    read_json_file,

    write_json_file,

)



from .....util import (

    ApplicationError,

    display,

)



from .. import (

    CoverageAnalyzeConfig,

)



TargetKey = t.TypeVar('TargetKey', int, tuple[int, int])

TFlexKey = t.TypeVar('TFlexKey', int, tuple[int, int], str)

NamedPoints = dict[str, dict[TargetKey, set[str]]]

IndexedPoints = dict[str, dict[TargetKey, set[int]]]

Arcs = dict[str, dict[tuple[int, int], set[int]]]

Lines = dict[str, dict[int, set[int]]]

TargetIndexes = dict[str, int]

TargetSetIndexes = dict[frozenset[int], int]





class CoverageAnalyzeTargetsConfig(CoverageAnalyzeConfig):

    





def make_report(target_indexes: TargetIndexes, arcs: Arcs, lines: Lines) -> dict[str, t.Any]:

    

    set_indexes: TargetSetIndexes = {}

    arc_refs = dict((path, dict((format_arc(arc), get_target_set_index(indexes, set_indexes)) for arc, indexes in data.items())) for path, data in arcs.items())

    line_refs = dict((path, dict((line, get_target_set_index(indexes, set_indexes)) for line, indexes in data.items())) for path, data in lines.items())



    report = dict(

        targets=[name for name, index in sorted(target_indexes.items(), key=lambda kvp: kvp[1])],

        target_sets=[sorted(data) for data, index in sorted(set_indexes.items(), key=lambda kvp: kvp[1])],

        arcs=arc_refs,

        lines=line_refs,

    )



    return report





def load_report(report: dict[str, t.Any]) -> tuple[list[str], Arcs, Lines]:

    

    try:

        target_indexes: list[str] = report['targets']

        target_sets: list[list[int]] = report['target_sets']

        arc_data: dict[str, dict[str, int]] = report['arcs']

        line_data: dict[str, dict[int, int]] = report['lines']

    except KeyError as ex:

        raise ApplicationError('Document is missing key "%s".' % ex.args) from None

    except TypeError:

        raise ApplicationError('Document is type "%s" instead of "dict".' % type(report).__name__) from None



    arcs = dict((path, dict((parse_arc(arc), set(target_sets[index])) for arc, index in data.items())) for path, data in arc_data.items())

    lines = dict((path, dict((int(line), set(target_sets[index])) for line, index in data.items())) for path, data in line_data.items())



    return target_indexes, arcs, lines





def read_report(path: str) -> tuple[list[str], Arcs, Lines]:

    

    try:

        report = read_json_file(path)

    except Exception as ex:

        raise ApplicationError('File "%s" is not valid JSON: %s' % (path, ex)) from None



    try:

        return load_report(report)

    except ApplicationError as ex:

        raise ApplicationError('File "%s" is not an aggregated coverage data file. %s' % (path, ex)) from None





def write_report(args: CoverageAnalyzeTargetsConfig, report: dict[str, t.Any], path: str) -> None:

    

    if args.explain:

        return



    write_json_file(path, report, formatted=False)



    display.info('Generated %d byte report with %d targets covering %d files.' % (

        os.path.getsize(path), len(report['targets']), len(set(report['arcs'].keys()) | set(report['lines'].keys())),

    ), verbosity=1)





def format_line(value: int) -> str:

    

    return str(value)                                                               





def format_arc(value: tuple[int, int]) -> str:

    

    return '%d:%d' % value





def parse_arc(value: str) -> tuple[int, int]:

    

    first, last = tuple(map(int, value.split(':')))

    return first, last





def get_target_set_index(data: set[int], target_set_indexes: TargetSetIndexes) -> int:

    

    return target_set_indexes.setdefault(frozenset(data), len(target_set_indexes))





def get_target_index(name: str, target_indexes: TargetIndexes) -> int:

    

    return target_indexes.setdefault(name, len(target_indexes))





def expand_indexes(

    source_data: IndexedPoints,

    source_index: list[str],

    format_func: c.Callable[[TargetKey], TFlexKey],

) -> dict[str, dict[TFlexKey, set[str]]]:

    

    combined_data: dict[str, dict[TFlexKey, set[str]]] = {}



    for covered_path, covered_points in source_data.items():

        combined_points = combined_data.setdefault(covered_path, {})



        for covered_point, covered_target_indexes in covered_points.items():

            combined_point = combined_points.setdefault(format_func(covered_point), set())



            for covered_target_index in covered_target_indexes:

                combined_point.add(source_index[covered_target_index])



    return combined_data





def generate_indexes(target_indexes: TargetIndexes, data: NamedPoints) -> IndexedPoints:

    

    results: IndexedPoints = {}



    for path, points in data.items():

        result_points = results[path] = {}



        for point, target_names in points.items():

            result_point = result_points[point] = set()



            for target_name in target_names:

                result_point.add(get_target_index(target_name, target_indexes))



    return results

