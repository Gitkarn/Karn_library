# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
import math

assert type(7 / 2) is float and type(6 / 3) is float  # Q1: B
x = 7
y = x
x = 10
assert y == 7                                 # Q2: 7
try:
    "3" + 4
except TypeError:
    pass                                      # Q3: B (TypeError)
else:
    raise AssertionError("TypeError가 나야 한다")
assert -7 // 2 == -4                          # Q4: C
assert 7 // 2 == 3 and type(7 // 2) is int    # 이론 3: 정수끼리의 //는 int
assert 7.0 // 2 == 3.0 and type(7.0 // 2) is float  # 이론 3: 한쪽이 float이면 float
assert 2 + 3 * 4 == 14 and (2 + 3) * 4 == 20  # 이론 3: 식의 계산 순서
assert 0.1 + 0.2 != 0.3 and math.isclose(0.1 + 0.2, 0.3)  # 이론 3: 소수 오차와 허용 오차
print("quiz ok")
