class DocumentCheck:
    source = "file"

    def __init__(self, path):
        self.path = path
        self.findings = []

    def add(self, message):
        self.findings.append(message)

    @classmethod
    def from_path(cls, path):
        if not cls.accepts_path(path):
            raise ValueError("expected a Markdown path")
        return cls(path)

    @staticmethod
    def accepts_path(path):
        return path.endswith(".md")


class PreviewCheck(DocumentCheck):
    source = "preview"


first = DocumentCheck("guide.md")
second = DocumentCheck("notes.md")
record = first.add
record("제목 누락")
DocumentCheck.add(first, "끝 줄 누락")
print("bound:", record.__self__ is first, record.__func__ is DocumentCheck.add)
print("findings:", first.findings, second.findings)

first.source = "stdin"
print("shadow:", first.source, second.source, DocumentCheck.source)
del first.source
print("lookup:", first.source)

try:
    PreviewCheck.from_path("notes.txt")
except ValueError as error:
    print("error:", type(error).__name__)
else:
    raise AssertionError("invalid suffix accepted")

preview = PreviewCheck.from_path("notes.md")
print("recovered:", type(preview).__name__, preview.source, preview.path)
