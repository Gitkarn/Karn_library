def apply(operation, text):
    return operation(text)


def make_counter():
    count = 0

    def step():
        nonlocal count
        count += 1
        return count

    return step


first = make_counter()
second = make_counter()
alias = first
print("독립 상태:", first(), alias(), second())
print("함수를 인자로:", apply(str.upper, "draft"))


def make_labels():
    late = [lambda: name for name in ("draft", "final")]
    fixed = [lambda name=name: name for name in ("draft", "final")]
    return late, fixed


late, fixed = make_labels()
print("늦은 조회:", [render() for render in late])
print("복구:", [render() for render in fixed])
