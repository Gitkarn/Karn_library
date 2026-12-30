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
    LineLength(-1)
except ValueError:
    pass
else:
    raise AssertionError("negative limit accepted")

lines = ["abc", "abcd"]
strict = Inspector(LineLength(3))
relaxed = Inspector(LineLength(4))
first = strict.inspect("guide.md", lines)
second = relaxed.inspect("guide.md", lines)
assert first.findings == [Finding(2, "line-length")]
assert second.findings == []
assert first.findings is not second.findings
print("limit 3:", first.findings)
print("limit 4:", second.findings)
