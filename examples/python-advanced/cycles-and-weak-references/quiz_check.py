from io import StringIO
from weakref import WeakValueDictionary, ref


class Node:
    pass


# Q1: 시작점에서 도달 가능한 두 객체에 강한 순환을 만든다.
parent, child = Node(), Node()
parent.child = child
child.parent = parent
assert parent.child.parent is parent
del child
assert parent.child.parent is parent

# Q2: 되돌아가는 링크만 약하게 바꾼다.
parent.child.parent = ref(parent)
owner = parent.child.parent()
assert owner is parent

# Q3: 약한 레지스트리의 값 조회는 등록 해제 후 실패한다.
registry = WeakValueDictionary({"scan": parent})
assert registry.get("scan") is parent
del registry["scan"]
assert registry.get("scan") is None
assert parent.child.parent() is parent

# Q4: super()가 MRO에서 다음 클래스의 구현을 찾아 약한 연결을 읽는다.
class Linked(Node):
    def owner(self):
        return super().owner()


class Tagged(Node):
    def owner(self):
        return self.parent()


class Trace(Linked, Tagged):
    pass


trace = Trace()
trace.parent = ref(parent)
assert trace.owner() is parent

# Q5: 예외가 전파돼도 객체가 살아 있는 동안 자원을 닫을 수 있다.
stream = StringIO("제목")
parent.stream = stream
try:
    with stream:
        raise ValueError("형식 오류")
except ValueError as error:
    assert str(error) == "형식 오류"
    assert parent.stream is stream and stream.closed
else:
    raise AssertionError("형식 오류가 전파되지 않았습니다")

print("퀴즈 확인 완료")
