class FindingKey:
    def __init__(self, path, line, code):
        self._parts = (path, line, code)

    def __repr__(self):
        path, line, code = self._parts
        return f"FindingKey({path!r}, {line!r}, {code!r})"

    def __str__(self):
        path, line, code = self._parts
        return f"{path}:{line} [{code}]"

    def __eq__(self, other):
        if type(self) is not type(other):
            return NotImplemented
        return self._parts == other._parts

    def __hash__(self):
        return hash(self._parts)


class DraftFinding:
    def __init__(self, key, message):
        self.key = key
        self.message = message

    def __eq__(self, other):
        if type(self) is not type(other):
            return NotImplemented
        return (self.key, self.message) == (other.key, other.message)


first = FindingKey("guide.md", 3, "heading")
duplicate = FindingKey("guide.md", 3, "heading")
print("repr:", repr(first))
print("str:", str(first))
print("same:", first is duplicate, first == duplicate, hash(first) == hash(duplicate))
print("foreign:", first.__eq__("heading") is NotImplemented, first == "heading")

draft = DraftFinding(first, "제목 누락")
try:
    counts = {draft: 1}
except TypeError as error:
    print("error:", type(error).__name__)
else:
    raise AssertionError("mutable value object became hashable")

counts = {draft.key: 1}
counts[duplicate] += 1
print("recovered:", len(counts), counts[first])
