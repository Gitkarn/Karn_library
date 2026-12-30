from functools import wraps
from inspect import signature

# Q1
def outer(label):
    return lambda: label


assert outer("a")() == "a" and outer("b")() == "b"

# Q2
order = []


def mark(label):
    order.append(f"evaluate {label}")

    def decorate(function):
        order.append(f"apply {label}")

        @wraps(function)
        def wrapper(*args, **kwargs):
            order.append(f"call {label}")
            return function(*args, **kwargs)

        return wrapper

    return decorate


@mark("outer")
@mark("inner")
def render(text, /, *, suffix="!"):
    """문자를 꾸민다."""
    order.append("body")
    return text + suffix


assert order == ["evaluate outer", "evaluate inner", "apply inner", "apply outer"]
order.clear()

# Q3, Q4
assert render("a", suffix="?") == "a?"
assert order == ["call outer", "call inner", "body"]
assert render.__name__ == "render" and render.__doc__ == "문자를 꾸민다."
assert signature(render) == signature(render.__wrapped__)
assert str(signature(render, follow_wrapped=False)) == "(*args, **kwargs)"

# Q5
try:
    render("a", "?")
except TypeError:
    pass
else:
    raise AssertionError("suffix must be keyword-only")

print("퀴즈 확인 완료")
