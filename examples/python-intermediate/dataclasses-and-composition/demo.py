from dataclasses import dataclass, field


@dataclass(frozen=True)
class Finding:
    line: int
    code: str


@dataclass
class Report:
    path: str
    findings: list[Finding] = field(default_factory=list)


@dataclass(frozen=True)
class LineLength:
    limit: int

    def __post_init__(self):
        if self.limit < 1:
            raise ValueError("line limit must be positive")

    def check(self, text):
        return len(text) > self.limit


@dataclass
class Inspector:
    rule: LineLength

    def inspect(self, path, lines):
        report = Report(path)
        for number, line in enumerate(lines, start=1):
            if self.rule.check(line):
                report.findings.append(Finding(number, "line-length"))
        return report


try:
    rule = LineLength(0)
except ValueError as error:
    print("error:", type(error).__name__)
else:
    raise AssertionError("invalid limit accepted")

inspector = Inspector(LineLength(5))
first = inspector.inspect("guide.md", ["intro", "too long"])
second = inspector.inspect("notes.md", ["short"])
print("recovered:", first)
print("independent:", second.findings, first.findings is second.findings)
print("value:", first.findings[0] == Finding(2, "line-length"))
