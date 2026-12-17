# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 난수는 값을 단언하지 않고 평균·비율·퍼짐을 이론값과의 넉넉한 허용 오차로만 확인한다(같은 시드의 값은 NumPy 빌드·환경이 다르면 같다는 보장이 없다).
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, erf, exp, pi, sqrt

import numpy as np


def phi(z):
    return (1 + erf(z / sqrt(2))) / 2


def pdf(x, mu, sigma):
    return exp(-((x - mu) ** 2) / (2 * sigma**2)) / (sigma * sqrt(2 * pi))


def simpson(f, a, b, n=2000):  # 밀도의 넓이를 직접 적분해 erf 공식을 검증한다
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


def moments(pmf):
    m = sum(k * q for k, q in enumerate(pmf))
    return m, sum((k - m) ** 2 * q for k, q in enumerate(pmf))


# 예측 문제
assert comb(3, 2) * 0.5**3 == 0.375

# Q1: 8강 복습(알려진 모수로 표준화)
assert (85 - 70) / 10 == 1.5

# 이론 1: 이산 PMF의 합은 1, 연속은 한 점의 확률이 0이고 밀도는 1을 넘을 수 있다
die = [F(1, 6)] * 6
assert sum(die) == 1 and all(q <= 1 for q in die)
width = F(1, 2)
density = 1 / width  # [0, 0.5] 균등
assert density == 2 and density * width == 1
assert (F(1, 4) - F(1, 4)) * density == 0 and (F(3, 10) - F(1, 10)) * density == F(2, 5)  # Q2
assert abs(simpson(lambda x: pdf(x, 0, 0.1), -1, 1) - 1) < 1e-9 and 3.98 < pdf(0, 0, 0.1) < 3.99  # σ=0.1이면 f(μ) ≈ 3.99

# 이론 2: 이항분포. 모든 성공/실패 열을 세어(시행이 독립이고 p가 같은 모형) 공식과 비교한다
n, p = 4, F(1, 3)
dist = [F(0)] * (n + 1)
for seq in product((0, 1), repeat=n):
    dist[sum(seq)] += p ** sum(seq) * (1 - p) ** (n - sum(seq))
assert dist == [comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)] and sum(dist) == 1
assert moments(dist) == (n * p, n * p * (1 - p))
# Q3: 복원 없는 추출은 독립이 아니다. 공 10개 중 빨강 3개를 줄세워(순열) 센다
balls = [1, 1, 1] + [0] * 7
orders = list(permutations(range(10), 3))
hyp = [F(0)] * 4
for o in orders:
    hyp[sum(balls[i] for i in o)] += F(1, len(orders))
assert hyp == [F(comb(3, k) * comb(7, 3 - k), comb(10, 3)) for k in range(4)]
assert all(F(sum(balls[o[j]] for o in orders), len(orders)) == F(3, 10) for j in range(3))  # 각 뽑기의 빨강 확률은 0.3
assert moments(hyp) == (F(9, 10), F(49, 100)) and F(3) * F(3, 10) * F(7, 10) == F(63, 100)
assert hyp[3] == F(1, 120) and F(3, 10) ** 3 == F(27, 1000) and float(F(3, 10) ** 3) == 0.027
assert len(list(combinations(range(10), 3))) == comb(10, 3)
# 독립이 아니어도 시행마다 성공확률이 p면 평균은 np: 같은 비트를 두 번 세면 평균은 2p지만 분산은 4p(1-p)
q = F(3, 10)
twice = [(1 - q), F(0), q]  # X = 0 또는 2
assert moments(twice) == (2 * q, 4 * q * (1 - q)) and 4 * q * (1 - q) != 2 * q * (1 - q)

# 독립이 없으면 시행마다 공정해도 이항이 아닐 수 있다(이 전체 복제 예에서는 아니다): 공정한 비트 하나를 세 번 복제하면 앞면이 정확히 두 번일 확률은 0(독립이면 3/8)
copies = {0: F(1, 2), 3: F(1, 2)}  # 성공 횟수는 0 아니면 3
assert copies.get(2, 0) == 0 != comb(3, 2) * F(1, 2) ** 3 == F(3, 8)
# 평균·표준편차만으로는 확률이 정해지지 않는다: 60·80이 각각 반인 분포도 평균 70, 표준편차 10이지만 P(60 ≤ X ≤ 80) = 1(정규는 0.6827)
two_point = {60: F(1, 2), 80: F(1, 2)}
assert sum(v * q for v, q in two_point.items()) == 70 and sum(q * (v - 70) ** 2 for v, q in two_point.items()) == 100
assert sum(q for v, q in two_point.items() if 60 <= v <= 80) == 1 != round(0.6827, 4)
# 구간과 연속성만으로는 밀도가 정해지지 않는다: [0, 0.5]의 대칭 삼각분포는 f(0.25) = 4이고 점확률은 여전히 0
assert simpson(lambda t: 16 * t if t <= 0.25 else 16 * (0.5 - t), 0, 0.5) > 0.999999 and 16 * 0.25 == 4

# NumPy 인자 순서: (n, p). 바꾸면 p=10이 되어 ValueError(Q4의 20, 0.25도 같은 순서)
rng = np.random.default_rng(11)
assert rng.binomial(10, 0.5, size=3).shape == (3,)
try:
    rng.binomial(0.5, 10)
except ValueError:
    pass
else:
    raise AssertionError
x = rng.binomial(20, 0.25, size=100_000)  # Q4: 평균 5, 분산 3.75
assert abs(x.mean() - 5) < 0.05 and abs(x.var() - 3.75) < 0.15

# 이론 3: erf로 만든 Φ를 밀도의 직접 적분과 비교(σ가 1이 아니어도 F(x) = Φ((x-μ)/σ))
assert phi(0) == 0.5 and abs(phi(-1.3) - (1 - phi(1.3))) < 1e-15 and abs(phi(1.96) - 0.9750021048517795) < 1e-12
for z in (-2.5, -1, 0.3, 1.5):
    assert abs(phi(z) - simpson(lambda t: pdf(t, 0, 1), -10, z)) < 1e-9
mu, sigma = 70, 10
assert abs((phi((80 - mu) / sigma) - phi((60 - mu) / sigma)) - simpson(lambda t: pdf(t, mu, sigma), 60, 80)) < 1e-9
assert [round(phi(k) - phi(-k), 4) for k in (1, 2, 3)] == [0.6827, 0.9545, 0.9973]
assert round(1 - phi(1.5), 4) == 0.0668

# 체비쇼프: 평균·분산이 있으면 μ±kσ 안의 확률 >= 1 - 1/k². 정규의 68-95-99.7과는 다르다(Q5)
bern = {0: F(9, 10), 1: F(1, 10)}  # 성공확률 0.1인 0/1 변수: μ = 1/10, σ = 3/10
mu_b, sd_b = F(1, 10), F(3, 10)
assert sum(q * (v - mu_b) ** 2 for v, q in bern.items()) == sd_b**2
inside = sum(q for v, q in bern.items() if abs(v - mu_b) < 2 * sd_b)
assert inside == F(9, 10) < F("0.95") and inside >= 1 - F(1, 4)  # 0.9는 0.95보다 작고 체비쇼프 0.75 이상은 지킨다
sd_u = 1 / sqrt(12)  # [0, 1] 균등분포의 표준편차
assert abs(2 * sd_u - 0.5774) < 1e-4 and 4 * sd_u > 1  # 1σ 안은 약 0.577, 2σ 안은 구간 전체

# 시뮬레이션: 이론값과의 허용 오차(표준오차의 5배 이상으로 넉넉히)
y = rng.normal(0, 2, size=100_000)  # scale은 표준편차
assert abs(y.var() - 4) < 0.2 and abs(y.var() - 2) > 1  # Q4: 분산이 4이지 2나 scale이 아니다
w = rng.normal(100, 15, size=100_000)
for k, want in ((1, 0.6827), (2, 0.9545), (3, 0.9973)):
    assert abs((abs(w - 100) < k * 15).mean() - want) < 0.01
u = rng.random(100_000)
assert abs((abs(u - 0.5) < sd_u).mean() - 2 * sd_u) < 0.01 and (abs(u - 0.5) < 2 * sd_u).all()
print("quiz ok")
