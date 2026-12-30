from contextlib import ExitStack
from io import StringIO
from weakref import WeakValueDictionary


class Session:
    pass


def remember(registry, name, session):
    registry[name] = session


def find_session(registry, name):
    session = registry.get(name)
    if session is None:
        raise LookupError(f"검사 세션 없음: {name}")
    return session


def read_documents(names, opener):
    texts = []
    with ExitStack() as stack:
        for name in names:
            stream = stack.enter_context(opener(name))
            texts.append(stream.read())
    return texts


registry = WeakValueDictionary()
session = Session()
remember(registry, "guide", session)
assert find_session(registry, "guide") is session
del registry["guide"]
try:
    find_session(registry, "guide")
except LookupError as error:
    assert str(error) == "검사 세션 없음: guide"
    print(error)
else:
    raise AssertionError("해제한 등록을 읽었습니다")

first = StringIO("제목\n")


def open_fixture(name):
    if name == "missing":
        raise FileNotFoundError(name)
    return first


try:
    read_documents(["guide", "missing"], open_fixture)
except FileNotFoundError:
    assert first.closed
    print("두 번째 열기 실패 뒤 첫 스트림 닫힘:", first.closed)
else:
    raise AssertionError("파일 열기 오류가 전파되지 않았습니다")

streams = {"guide": StringIO("제목\n"), "notes": StringIO("메모\n")}
assert read_documents(["guide", "notes"], streams.__getitem__) == ["제목\n", "메모\n"]
assert all(stream.closed for stream in streams.values())
print("새 스트림으로 재시도 완료")
