from dataclasses import FrozenInstanceError, dataclass, field


@dataclass
class Report:
    path: str
    findings: list[str] = field(default_factory=list)


@dataclass
class Preview(Report):
    pass


# Q1: 생성된 동등성은 같은 타입에서 필드를 비교한다.
assert Report("guide.md") == Report("guide.md")
assert Report("guide.md") != Report("notes.md")
assert Report("guide.md") != Preview("guide.md")

# Q2: 기본값을 생략하면 새 목록을 얻는다.
a, b = Report("guide.md"), Report("guide.md")
a.findings.append("heading")
assert b.findings == [] and a.findings is not b.findings

# Q3: 명시한 목록은 복사하지 않는다.
given = []
report = Report("guide.md", given)
given.append("newline")
assert report.findings is given and report.findings == ["newline"]


# Q4: frozen은 필드 재대입을 막지만 내부 목록을 동결하지 않는다.
@dataclass(frozen=True)
class Snapshot:
    labels: list[str] = field(default_factory=list)


snapshot = Snapshot()
try:
    snapshot.labels = []
except FrozenInstanceError:
    pass
else:
    raise AssertionError("field rebinding should fail")
snapshot.labels.append("heading")
assert snapshot.labels == ["heading"]
try:
    hash(snapshot)
except TypeError:
    pass
else:
    raise AssertionError("a list field should not be hashable")


# Q5: 검사기가 가진 규칙을 바꾸면 검사 결과가 바뀐다.
@dataclass(frozen=True)
class Rule:
    limit: int

    def check(self, text):
        return len(text) > self.limit


@dataclass
class Inspector:
    rule: Rule

    def check(self, text):
        return self.rule.check(text)


assert Inspector(Rule(3)).check("abcd")
assert not Inspector(Rule(4)).check("abcd")
print("퀴즈 확인 완료")
