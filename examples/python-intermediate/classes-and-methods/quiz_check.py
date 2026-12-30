class Session:
    source = "file"
    shared = []

    def __init__(self):
        self.findings = []

    def add(self, code):
        self.findings.append(code)

    @classmethod
    def create(cls):
        return cls()

    @staticmethod
    def accepts(path):
        return path.endswith(".md")


class Preview(Session):
    source = "preview"


a, b = Session(), Session()

# Q1: 클래스에서 찾은 목록은 같은 객체다.
a.shared.append("heading")
assert a.shared is b.shared and b.shared == ["heading"]

# Q2: 인스턴스 속성을 지우면 다시 클래스에서 찾는다.
a.source = "stdin"
assert (a.source, b.source, Session.source) == ("stdin", "file", "file")
del a.source
assert a.source == "file"

# Q3: 바인딩된 메서드는 인스턴스를 기억한다.
add = a.add
add("heading")
Session.add(a, "newline")
assert add.__self__ is a and a.findings == ["heading", "newline"]

# Q4: 서브클래스로 호출하면 그 클래스가 cls다.
assert type(Preview.create()) is Preview

# Q5: 정적 메서드에는 인스턴스가 자동 전달되지 않는다.
assert Session.accepts("guide.md") and a.accepts("guide.md")
assert not a.accepts("guide.txt")

print("퀴즈 확인 완료")
