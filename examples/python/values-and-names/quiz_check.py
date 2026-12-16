# 확인 퀴즈의 정답을 실행으로 검증한다. 강의 본문의 정답과 반드시 일치해야 한다.
assert type(7 / 2) is float                   # Q1: B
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
assert 6 / 3 == 2.0 and type(6 / 3) is float  # 이론 3: 나누어떨어져도 float
assert 2 + 3 * 4 == 14 and (2 + 3) * 4 == 20  # 이론 3: 식의 계산 순서
print("quiz ok")
