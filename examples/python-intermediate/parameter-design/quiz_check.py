# Q1
original = [[]]
snapshot = original.copy()
assert snapshot is not original and snapshot[0] is original[0]

# Q2
def make_call(item, /, *, mode):
    return item, mode


assert make_call("draft", mode="read") == ("draft", "read")
for bad_call in (
    lambda: make_call(item="draft", mode="read"),
    lambda: make_call("draft", "read"),
    lambda: make_call("draft"),
):
    try:
        bad_call()
    except TypeError:
        pass
    else:
        raise AssertionError("invalid argument binding succeeded")

# Q3
def shared(item, *, bag=[]):
    bag.append(item)
    return bag


assert shared("a") == ["a"]
assert shared("b") == ["a", "b"]

# Q4
def record(item, *, bag=None):
    if bag is None:
        bag = []
    bag.append(item)
    return bag


supplied = []
assert record("a", bag=supplied) is supplied and supplied == ["a"]
assert record("b") == ["b"]

# Q5
unset = object()


def mode(*, value=unset):
    return "unchanged" if value is unset else value


assert mode() == "unchanged" and mode(value=None) is None
print("퀴즈 확인 완료")
