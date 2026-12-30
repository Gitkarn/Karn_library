class DocumentLines:
    def __init__(self, lines):
        self.lines = tuple(lines)

    def __iter__(self):
        return iter(self.lines)


def blank_line_numbers(lines):
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            yield number


def summarize(lines):
    numbers = list(blank_line_numbers(lines))
    return len(numbers), numbers


lines = DocumentLines(["title", "", "  ", "body"])
left, right = iter(lines), iter(lines)
assert next(left) == "title" and next(right) == "title"
stream = blank_line_numbers(lines)
assert next(stream) == 2 and list(stream) == [3] and list(stream) == []
assert summarize(lines) == summarize(lines) == (2, [2, 3])
assert summarize(iter(lines)) == (2, [2, 3])
assert summarize([]) == (0, [])
print("summary:", summarize(lines))
