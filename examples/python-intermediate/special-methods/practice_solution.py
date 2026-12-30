class Finding:
    def __init__(self, path, line, code):
        self.path = path
        self.line = line
        self.code = code

    def __repr__(self):
        return f"Finding({self.path!r}, {self.line!r}, {self.code!r})"

    def __eq__(self, other):
        if type(self) is not type(other):
            return NotImplemented
        return self.key() == other.key()

    def key(self):
        return (self.path, self.line, self.code)


def count_findings(findings):
    counts = {}
    for finding in findings:
        key = finding.key()
        counts[key] = counts.get(key, 0) + 1
    return counts


a = Finding("guide.md", 3, "heading")
b = Finding("guide.md", 3, "heading")
c = Finding("guide.md", 4, "heading")
assert a == b and a != c
assert a.__eq__(None) is NotImplemented
counts = count_findings([a, b, c])
assert counts == {("guide.md", 3, "heading"): 2, ("guide.md", 4, "heading"): 1}
print(repr(a))
print(counts)
