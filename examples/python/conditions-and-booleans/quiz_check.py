# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
age = "20"  # input()이 돌려주는 것과 같은 str
try:
    age > 18
except TypeError:
    pass                                      # Q1: C (str과 int는 크기를 비교할 수 없다)
else:
    raise AssertionError("TypeError가 나야 한다")
assert (age == 18) is False and int(age) > 18  # Q1: ==는 오류 없이 False, int로 바꾸면 비교된다
assert (5 and 7) == 7 and (0 or 3) == 3       # Q2: B
out = []
x = 15
if x > 10:
    out.append("A")
if x > 5:
    out.append("B")
elif x > 0:
    out.append("C")
assert out == ["A", "B"]                      # Q3: A, B
try:
    compile("x = 3\nif x = 3:\n    pass", "<퀴즈>", "exec")
except SyntaxError:
    pass                                      # Q4: =는 대입이라 조건 자리에 쓸 수 없다
else:
    raise AssertionError("SyntaxError가 나야 한다")
assert bool("0") and not bool(0) and not bool("") and not bool(None)  # Q5: '0'만 참
assert ("10" < "9") and ("Z" < "a") and 1 < 5 < 9 and not (1 < 5 < 3)  # 이론 1
assert 3 == 3.0 and (3 < 5) is True and True + True == 2 and True == 1  # 이론 1: bool은 int의 한 종류
assert 0.1 + 0.2 != 0.3                       # 이론 1: 01강의 소수 오차
assert bool(0.0) is False and bool("False") is True and bool(-1) is True  # 이론 3
assert (not True or True) is True and (True or False and False) is True  # 이론 3: not > and > or
count = 0
assert (count != 0 and 10 / count > 1) is False  # 이론 3: 단축 평가
assert ("" or "기본값") == "기본값" and ("값" or "기본값") == "값" and (0 and 1) == 0  # 이론 3
try:
    compile("if True:\nprint(1)", "<퀴즈>", "exec")
except IndentationError:
    pass                                      # 이론 2: 들여쓰기 오류
else:
    raise AssertionError("IndentationError가 나야 한다")
print("quiz ok")
