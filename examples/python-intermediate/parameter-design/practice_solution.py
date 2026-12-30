UNSET = object()


def add_marker(marker, /, *, markers=None):
    if markers is None:
        markers = []
    markers.append(marker)
    return markers


def choose_owner(*, owner=UNSET):
    if owner is UNSET:
        return "keep"
    if owner is None:
        return "clear"
    return owner


def stamp(*parts, prefix):
    return prefix + ": " + " / ".join(parts)


print(add_marker("draft"), add_marker("review"))
custom = []
assert add_marker("final", markers=custom) is custom
print(custom)
print(choose_owner(), choose_owner(owner=None), choose_owner(owner="reader"))
print(stamp("draft", "review", prefix="status"))
