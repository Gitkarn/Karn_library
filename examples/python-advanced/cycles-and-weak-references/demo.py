from io import StringIO
from weakref import ref


class Scan:
    def __init__(self):
        self.findings = []


class Finding:
    def __init__(self, scan, line):
        self.scan_ref = ref(scan)
        self.line = line

    def scan(self):
        owner = self.scan_ref()
        if owner is None:
            raise LookupError("검사 세션이 끝났습니다")
        return owner


scan = Scan()
finding = Finding(scan, 1)
scan.findings.append(finding)
assert finding.scan() is scan
print("검사에 연결된 줄:", finding.line)

try:
    with StringIO("제목\n") as stream:
        scan.stream = stream
        assert stream.readline() == "제목\n"
        raise ValueError("문서 형식 오류")
except ValueError as error:
    assert str(error) == "문서 형식 오류"
    assert scan.stream.closed
else:
    raise AssertionError("문서 형식 오류가 전파되지 않았습니다")

assert finding.scan() is scan
print("세션이 살아 있는 동안 스트림 닫힘:", scan.stream.closed)
