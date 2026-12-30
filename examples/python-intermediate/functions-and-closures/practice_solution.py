def normalize(text, operation):
    return operation(text.strip())


def make_total():
    total = 0

    def add(amount):
        nonlocal total
        total += amount
        return total

    return add


def make_label(name):
    def render():
        return f"[{name}]"

    return render


def build_labels(names):
    return [make_label(name) for name in names]


print(normalize(" draft ", str.upper))
first, second = make_total(), make_total()
print(first(2), first(3), second(7))
renderers = build_labels(["draft", "final"])
print([render() for render in renderers])
