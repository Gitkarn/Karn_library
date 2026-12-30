# Q1
def bad(pieces=[]):
    return pieces


assert bad() is bad()

# Q2
def evaluate(operation):
    return operation("draft")


assert evaluate(str.upper) == "DRAFT"

# Q3
def counter_pair():
    count = 0

    def fail():
        count += 1
        return count

    def step():
        nonlocal count
        count += 1
        return count

    return fail, step


fail, step = counter_pair()
try:
    fail()
except UnboundLocalError:
    pass
else:
    raise AssertionError("the local count has no value yet")
assert (step(), step(), counter_pair()[1]()) == (1, 2, 1)

# Q4, Q5
late = [lambda: name for name in ("a", "b")]
fixed = [lambda name=name: name for name in ("a", "b")]
assert [get() for get in late] == ["b", "b"]
assert [get() for get in fixed] == ["a", "b"]
print("퀴즈 확인 완료")
