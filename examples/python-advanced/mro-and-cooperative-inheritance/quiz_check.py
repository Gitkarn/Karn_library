class Stop:
    def visit(self):
        return ["stop"]


class Left(Stop):
    def visit(self):
        return ["left", *super().visit()]


class Right(Stop):
    def visit(self):
        return ["right", *super().visit()]


class Both(Left, Right):
    pass


class Reverse(Right, Left):
    pass


# Q1: 다이아몬드 구조에서 공통 조상은 MRO에 한 번만 들어간다.
assert Both.__mro__ == (Both, Left, Right, Stop, object)

# Q2: Left에서의 super()는 Both 객체의 MRO에서 Right로 이어진다.
assert super(Left, Both()).visit() == ["right", "stop"]
assert Left().visit() == ["left", "stop"]

# Q3: 협력 메서드는 같은 계약으로 한 번씩 호출하고 기반 순서 변경을 따른다.
assert Both().visit() == ["left", "right", "stop"]
assert Reverse().visit() == ["right", "left", "stop"]

# Q4: 클래스가 서로 반대 순서를 요구하면 정의부터 실패한다.
try:
    class Conflict(Both, Reverse):
        pass
except TypeError:
    assert Both().visit().count("stop") == 1
else:
    raise AssertionError("충돌하는 MRO를 허용했습니다")

# Q5: 호출을 전달하지 않는 구현은 뒤쪽 단계를 건너뛴다.
class Skip(Stop):
    def visit(self):
        return ["skip"]


class Skipped(Skip, Right):
    pass


assert Right in Skipped.__mro__ and Skipped().visit() == ["skip"]
print("퀴즈 확인 완료")
