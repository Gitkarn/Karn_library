class DocumentCheck:
    source = "file"

    def __init__(self, path):
        self.path = path
        self.findings = []

    def add(self, message):
        self.findings.append(message)

    @classmethod
    def for_preview(cls, stem):
        return cls(stem + ".md")

    @staticmethod
    def accepts_path(path):
        return path.endswith(".md")


class PreviewCheck(DocumentCheck):
    source = "preview"


first = DocumentCheck("guide.md")
second = DocumentCheck("notes.md")
record = first.add
record("heading")
assert first.findings == ["heading"] and second.findings == []

preview = PreviewCheck.for_preview("draft")
assert type(preview) is PreviewCheck and preview.source == "preview"
assert preview.path == "draft.md"
assert not DocumentCheck.accepts_path("draft.txt")
assert preview.accepts_path(preview.path)
print(first.findings, second.findings)
print(preview.source, preview.path)
