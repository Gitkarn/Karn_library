# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 난수는 값을 단언하지 않고 비율·평균·퍼짐 같은 성질을 넉넉한 허용 오차로만 확인한다(같은 시드의 값은 NumPy 빌드·환경이 다르면 같다는 보장이 없다).
from fractions import Fraction as F
from itertools import product

import numpy as np

# Q1: 8강 복습
assert np.median(np.array([2, 4, 6, 8])) == 5.0 and 5 not in (2, 4, 6, 8)

space = set(product(range(1, 7), repeat=2))


def ev(f):
    return {w for w in space if f(w)}


def P(e):
    return F(len(e), len(space))


def cond(a, b):
    return P(a & b) / P(b)  # P(b) > 0일 때만 정의된다


# 확률의 성질: 동등하게 가능한 표본공간에서 0 <= P <= 1, P(S) = 1, 여사건, 일반 덧셈
A, B = ev(lambda w: sum(w) == 8), ev(lambda w: w[0] % 2 == 0)
assert P(space) == 1 and P(set()) == 0 and P(space - A) == 1 - P(A) and P(A | B) == P(A) + P(B) - P(A & B)
assert P(A | B) != P(A) + P(B)                      # 배반이 아니면 단순 합은 틀린다
sums = {s: P(ev(lambda w, s=s: sum(w) == s)) for s in range(2, 13)}
assert sums[7] == F(1, 6) and sums[2] == F(1, 36) and sum(sums.values()) == 1  # 합 2~12는 동등하지 않다

# 조건부확률: P(A|B) = P(A∩B) / P(B), 곱셈 규칙, P(A|B) != P(B|A) (Q3)
assert (P(A), P(B), P(A & B)) == (F(5, 36), F(1, 2), F(1, 12))
assert cond(A, B) == F(1, 6) and cond(B, A) == F(3, 5) and P(A & B) == P(B) * cond(A, B) == P(A) * cond(B, A)
try:
    cond(A, set())
except ZeroDivisionError:
    pass                                            # P(B) = 0이면 조건부확률은 정의되지 않는다
else:
    raise AssertionError

# 독립: P(A∩B) = P(A)P(B). P(B) > 0이면 P(A|B) = P(A)와 같은 말
def indep(a, b):
    return P(a & b) == P(a) * P(b)


C, D = ev(lambda w: w[0] % 2 == 0), ev(lambda w: w[1] >= 5)
assert indep(C, D) and cond(C, D) == P(C) and not indep(A, B) and cond(A, B) != P(A)
# 배반 != 독립 (Q2): 주사위 한 번의 {1}과 {2}는 배반이지만 P(교집합) = 0 != 1/6 * 1/6
assert F(0) != F(1, 6) * F(1, 6)
lo, hi = ev(lambda w: sum(w) == 2), ev(lambda w: sum(w) == 12)
assert lo & hi == set() and not indep(lo, hi) and P(lo | hi) == P(lo) + P(hi)
# 독립이어도 배반이 아니다: 첫 주사위가 짝수 / 둘째가 5 이상
assert indep(C, D) and C & D != set()
# 직관과 다른 독립: 합이 7인 사건과 첫 주사위가 6인 사건
assert indep(ev(lambda w: sum(w) == 7), ev(lambda w: w[0] == 6))
# 확률 0인 사건(여기서는 공집합)은 모든 사건과 독립이면서 배반
assert indep(set(), B) and set() & B == set()
# 교집합의 확률이 0이어도 비어 있지 않을 수 있고, 그때는 단순 합이 맞는다(결과 3개, 확률 1/2·1/2·0)
wt = {"h": F(1, 2), "t": F(1, 2), "z": F(0)}
pw = lambda e: sum((wt[o] for o in e), F(0))
e1, e2 = {"h", "z"}, {"t", "z"}
assert e1 & e2 == {"z"} and pw(e1 | e2) == pw(e1) + pw(e2)
assert pw({"h", "t"} | {"h"}) != pw({"h", "t"}) + pw({"h"})  # 교집합의 확률이 0이 아니면 단순 합은 틀린다

# 기댓값(Q5): 선형성은 독립이 필요 없다
xs = [F(x) for x in range(1, 7)]
EX = sum(x / 6 for x in xs)
assert EX == F(7, 2) and EX not in xs               # 가능한 값이 아니어도 된다
assert sum(F(x + (7 - x), 6) for x in range(1, 7)) == 7 == EX + EX   # Y = 7 - X는 X에 완전히 종속
assert sum(F(x * (7 - x), 6) for x in range(1, 7)) != EX * EX        # 독립이 아니면 E[XY] != E[X]E[Y]일 수 있다
assert sum(F(x * y, 36) for x, y in space) == EX * EX                # 독립이면 곱의 기댓값 = 기댓값의 곱
# E[XY] = E[X]E[Y]여도 독립이 아니다: X는 {-1, 0, 1} 균등, Y = X^2
vals = [-1, 0, 1]
EXv, EYv, EXY = F(sum(vals), 3), F(sum(v * v for v in vals), 3), F(sum(v ** 3 for v in vals), 3)
assert EXY == EXv * EYv == 0
assert F(1, 3) != F(1, 3) * F(2, 3)                 # P(X=1, Y=1) = 1/3, P(X=1)P(Y=1) = 1/3 * 2/3

# 독립 가정이 없으면 공정해도 다음이 1일 수 있다: 공정한 비트 하나를 여섯 번 복제
bit = np.random.default_rng(1).random(10_000) < 0.5
six = np.tile(bit[:, None], (1, 6))
assert abs(six.mean() - 0.5) < 0.02 and six[six[:, :5].all(axis=1), 5].all()
# 같은 시드·호출 순서·인자면 같은 값. 호출 순서나 인자가 달라지면 달라질 수 있고 일치는 보장되지 않는다(예로 random()을 한 번 더 부르면 달라진다)
g1, g2 = np.random.default_rng(5), np.random.default_rng(5)
assert np.array_equal(g1.random(3), g2.random(3))
g1.random()
assert not np.array_equal(g1.random(3), g2.random(3))

# 큰 수의 법칙과 시뮬레이션(허용 오차는 표준오차의 열 배 이상)
rng = np.random.default_rng(11)
flips = rng.random(200_000) < 0.5
assert flips.dtype == bool and abs(flips.mean() - 0.5) < 0.01          # 표준오차 약 0.0011
five = flips[:-5] & flips[1:-4] & flips[2:-3] & flips[3:-2] & flips[4:-1]
assert five.sum() > 3_000 and abs(flips[5:][five].mean() - 0.5) < 0.05  # Q4: 연속 뒤에도 0.5(표준오차 약 0.0065)
# 비율은 모이지만 앞면 수와 n/2의 차이는 커진다(√n 규모)
small, large = rng.binomial(100, 0.5, size=20_000), rng.binomial(10_000, 0.5, size=20_000)
assert (large / 10_000).std() < (small / 100).std() / 5                # 비율의 흩어짐은 약 1/10
assert 8 < (large - 5_000).std() / (small - 50).std() < 12            # 개수 차이의 흩어짐은 약 10배
assert abs(rng.integers(1, 7, size=100_000).mean() - 3.5) < 0.05
assert abs(rng.integers(1, 7, size=(100_000, 2)).sum(axis=1).mean() - 7) < 0.1
print("quiz ok")
