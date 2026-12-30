from dataclasses import dataclass, field


@dataclass(frozen=True)
class Finding:
    line: int
    code: str


@dataclass
class Report:
    path: str
    # 1. 새 목록을 만드는 기본 팩토리로 findings를 선언하세요.


@dataclass(frozen=True)
class LineLength:
    limit: int

    def __post_init__(self):
        # 2. 1보다 작은 한도를 거부하세요.
        pass

    def check(self, text):
        return len(text) > self.limit


@dataclass
class Inspector:
    rule: LineLength

    def inspect(self, path, lines):
        # 3. 넘겨받은 규칙으로 검사하고 새 보고서를 채우세요.
        return Report(path)
