

from __future__ import annotations



import abc

import dataclasses

import datetime

import decimal



from xml.dom import minidom



                           

from xml.etree import ElementTree as ET





@dataclasses.dataclass

class TestResult(metaclass=abc.ABCMeta):

    



    output: str | None = None

    message: str | None = None

    type: str | None = None



    def __post_init__(self):

        if self.type is None:

            self.type = self.tag



    @property

    @abc.abstractmethod

    def tag(self) -> str:

        



    def get_attributes(self) -> dict[str, str]:

        

        return _attributes(

            message=self.message,

            type=self.type,

        )



    def get_xml_element(self) -> ET.Element:

        

        element = ET.Element(self.tag, self.get_attributes())

        element.text = self.output



        return element





@dataclasses.dataclass

class TestFailure(TestResult):

    



    @property

    def tag(self) -> str:

        

        return 'failure'





@dataclasses.dataclass

class TestError(TestResult):

    



    @property

    def tag(self) -> str:

        

        return 'error'





@dataclasses.dataclass

class TestCase:

    



    name: str

    assertions: int | None = None

    classname: str | None = None

    status: str | None = None

    time: decimal.Decimal | None = None



    errors: list[TestError] = dataclasses.field(default_factory=list)

    failures: list[TestFailure] = dataclasses.field(default_factory=list)

    skipped: str | None = None

    system_out: str | None = None

    system_err: str | None = None



    is_disabled: bool = False



    @property

    def is_failure(self) -> bool:

        

        return bool(self.failures)



    @property

    def is_error(self) -> bool:

        

        return bool(self.errors)



    @property

    def is_skipped(self) -> bool:

        

        return bool(self.skipped)



    def get_attributes(self) -> dict[str, str]:

        

        return _attributes(

            assertions=self.assertions,

            classname=self.classname,

            name=self.name,

            status=self.status,

            time=self.time,

        )



    def get_xml_element(self) -> ET.Element:

        

        element = ET.Element('testcase', self.get_attributes())



        if self.skipped:

            ET.SubElement(element, 'skipped').text = self.skipped



        element.extend([error.get_xml_element() for error in self.errors])

        element.extend([failure.get_xml_element() for failure in self.failures])



        if self.system_out:

            ET.SubElement(element, 'system-out').text = self.system_out



        if self.system_err:

            ET.SubElement(element, 'system-err').text = self.system_err



        return element





@dataclasses.dataclass

class TestSuite:

    



    name: str

    hostname: str | None = None

    id: str | None = None

    package: str | None = None

    timestamp: datetime.datetime | None = None



    properties: dict[str, str] = dataclasses.field(default_factory=dict)

    cases: list[TestCase] = dataclasses.field(default_factory=list)

    system_out: str | None = None

    system_err: str | None = None



    def __post_init__(self):

        if self.timestamp and self.timestamp.tzinfo != datetime.timezone.utc:

            raise ValueError(f'timestamp.tzinfo must be {datetime.timezone.utc!r}')



    @property

    def disabled(self) -> int:

        

        return sum(case.is_disabled for case in self.cases)



    @property

    def errors(self) -> int:

        

        return sum(case.is_error for case in self.cases)



    @property

    def failures(self) -> int:

        

        return sum(case.is_failure for case in self.cases)



    @property

    def skipped(self) -> int:

        

        return sum(case.is_skipped for case in self.cases)



    @property

    def tests(self) -> int:

        

        return len(self.cases)



    @property

    def time(self) -> decimal.Decimal:

        

        return decimal.Decimal(sum(case.time for case in self.cases if case.time))



    def get_attributes(self) -> dict[str, str]:

        

        return _attributes(

            disabled=self.disabled,

            errors=self.errors,

            failures=self.failures,

            hostname=self.hostname,

            id=self.id,

            name=self.name,

            package=self.package,

            skipped=self.skipped,

            tests=self.tests,

            time=self.time,

            timestamp=self.timestamp.replace(tzinfo=None).isoformat(timespec='seconds') if self.timestamp else None,

        )



    def get_xml_element(self) -> ET.Element:

        

        element = ET.Element('testsuite', self.get_attributes())



        if self.properties:

            ET.SubElement(element, 'properties').extend([ET.Element('property', dict(name=name, value=value)) for name, value in self.properties.items()])



        element.extend([test_case.get_xml_element() for test_case in self.cases])



        if self.system_out:

            ET.SubElement(element, 'system-out').text = self.system_out



        if self.system_err:

            ET.SubElement(element, 'system-err').text = self.system_err



        return element





@dataclasses.dataclass

class TestSuites:

    



    name: str | None = None



    suites: list[TestSuite] = dataclasses.field(default_factory=list)



    @property

    def disabled(self) -> int:

        

        return sum(suite.disabled for suite in self.suites)



    @property

    def errors(self) -> int:

        

        return sum(suite.errors for suite in self.suites)



    @property

    def failures(self) -> int:

        

        return sum(suite.failures for suite in self.suites)



    @property

    def tests(self) -> int:

        

        return sum(suite.tests for suite in self.suites)



    @property

    def time(self) -> decimal.Decimal:

        

        return decimal.Decimal(sum(suite.time for suite in self.suites))



    def get_attributes(self) -> dict[str, str]:

        

        return _attributes(

            disabled=self.disabled,

            errors=self.errors,

            failures=self.failures,

            name=self.name,

            tests=self.tests,

            time=self.time,

        )



    def get_xml_element(self) -> ET.Element:

        

        element = ET.Element('testsuites', self.get_attributes())

        element.extend([suite.get_xml_element() for suite in self.suites])



        return element



    def to_pretty_xml(self) -> str:

        

        return _pretty_xml(self.get_xml_element())





def _attributes(**kwargs) -> dict[str, str]:

    

    return {key: str(value) for key, value in kwargs.items() if value is not None}





def _pretty_xml(element: ET.Element) -> str:

    

    return minidom.parseString(ET.tostring(element, encoding='unicode')).toprettyxml()

