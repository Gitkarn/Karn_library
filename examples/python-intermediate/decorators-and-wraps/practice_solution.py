from functools import wraps
from inspect import signature


def preserve(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        return function(*args, **kwargs)

    return wrapper


def mark(label, events):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            events.append(label)
            return function(*args, **kwargs)

        return wrapper

    return decorate


def audit(events):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            try:
                return function(*args, **kwargs)
            finally:
                events.append("end")

        return wrapper

    return decorate


@preserve
def render(text, /, *, suffix):
    """문서를 표시한다."""
    return text + suffix


events = []


@audit(events)
@mark("outer", events)
@mark("inner", events)
def read_label(text):
    if not text:
        raise ValueError("empty label")
    return text.upper()


print(render.__name__, signature(render), render("draft", suffix="?"))
print(read_label("draft"), events)
events.clear()
try:
    read_label("")
except ValueError as error:
    print(type(error).__name__, events)
