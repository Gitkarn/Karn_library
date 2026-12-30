from contextlib import ExitStack
from weakref import WeakValueDictionary


class Session:
    pass


def remember(registry, name, session):
    # 1. 레지스트리에 세션을 등록하세요.
    pass


def find_session(registry, name):
    # 2. 세션이 없으면 호출자가 이해할 오류를 내세요.
    pass


def read_documents(names, opener):
    # 3. 모든 스트림을 ExitStack에 등록하고 텍스트를 읽으세요.
    pass


registry = WeakValueDictionary()
