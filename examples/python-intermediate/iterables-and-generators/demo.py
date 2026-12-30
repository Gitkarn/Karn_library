def long_lines(lines, limit):
    for number, line in enumerate(lines, start=1):
        print("visit:", number)
        if len(line) > limit:
            yield number, line


lines = ["ok", "too long", "also long"]
stream = long_lines(lines, 5)
print("same iterator:", iter(stream) is stream)
print("first:", next(stream))
print("remaining:", list(stream))
try:
    next(stream)
except StopIteration:
    print("error: StopIteration")
else:
    raise AssertionError("exhausted iterator yielded an item")

print("reused:", list(stream))
snapshot = list(long_lines(lines, 5))
print("recovered:", snapshot)
print("count and report:", len(snapshot), [number for number, _ in snapshot])
