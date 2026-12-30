from functools import wraps
from inspect import signature


def traced(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print("호출:", function.__name__)
        return function(*args, **kwargs)

    return wrapper


@traced
def title(text, /, *, suffix="!"):
    """제목을 만든다."""
    return text.title() + suffix


print("함수 정보:", title.__name__, title.__doc__)
print("시그니처:", signature(title))
try:
    title("draft", "?")
except TypeError as error:
    print("잘못된 호출:", type(error).__name__)
    print("복구:", title("draft", suffix="?"))
