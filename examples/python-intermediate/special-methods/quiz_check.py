class Key:
    def __init__(self, code):
        self._code = code

    def __eq__(self, other):
        if type(self) is not type(other):
            return NotImplemented
        return self._code == other._code

    def __hash__(self):
        # 충돌을 재현하기 위해 일부러 상수를 반환합니다.
        return 0


class Mutable:
    def __eq__(self, other):
        if type(self) is not type(other):
            return NotImplemented
        return True


# Q1: 연산자가 사용하는 특수 메서드는 클래스에 둔다.
class Sized:
    def __len__(self):
        return 2


value = Sized()
value.__len__ = lambda: 99
assert value.__len__() == 99 and len(value) == 2

# Q2: 지원하지 않는 피연산자와 비교한다.
a, b = Key("heading"), Key("heading")
assert a.__eq__("heading") is NotImplemented
assert not (a == "heading")

# Q3: 같은 값은 같은 해시를 갖고 키를 공유한다.
assert a is not b and a == b and hash(a) == hash(b)
assert {a: 1}[b] == 1

# Q4: 해시 충돌은 동등성을 뜻하지 않는다.
c = Key("newline")
assert hash(a) == hash(c) and a != c and len({a, c}) == 2

# Q5: __eq__만 정의하면 기본 해시를 쓸 수 없다.
assert Mutable.__hash__ is None
try:
    hash(Mutable())
except TypeError:
    pass
else:
    raise AssertionError("expected an unhashable instance")

print("퀴즈 확인 완료")
