# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 난수는 값을 단언하지 않고 비율을 이론값과의 넉넉한 허용 오차로만 확인한다(같은 시드의 값은 NumPy 빌드·환경이 다르면 같다는 보장이 없다).
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, sqrt
from statistics import NormalDist

import numpy as np

rng = np.random.default_rng(31)


def tail(n, k):  # H0(앞면 확률 1/2) 아래 P(앞면 >= k)
    c, s = comb(n, k), 0
    for j in range(k, n + 1):  # comb(n, j + 1) = comb(n, j) * (n - j) / (j + 1)로 이어 가며 더한다(큰 n에서 빠르다)
        s, c = s + c, c * (n - j) // (j + 1)
    return F(s, 2**n)


def reject_prob(n, p, c):  # 앞면이 c번 이상이거나 n-c번 이하이면 기각할 확률(정확한 계산)
    return sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1) if k >= c or k <= n - c)


def critical(n, alpha):
    return next(c for c in range(n // 2 + 1, n + 2) if 2 * tail(n, c) <= alpha)


def perm_p(a, b, B):  # 평균 차에 대한 순열검정의 몬테카를로 p-값(양측). 동점이 소수 오차로 갈리지 않게 1e-12를 뺀다
    x = np.concatenate([a, b])
    perm = rng.permuted(np.tile(x, (B, 1)), axis=1)
    t = np.abs(perm[:, : len(a)].mean(axis=1) - perm[:, len(a):].mean(axis=1))
    return (1 + (t >= abs(a.mean() - b.mean()) - 1e-12).sum()) / (B + 1)


# 예측 문제: 독립 시행의 공정한 동전 10번 중 앞면 9번 이상의 확률은 0.05보다 작다. 정의대로 1024가지 열을 모두 세도 같다
# 독립이 보장되지 않으면 이 계산이 맞는다는 보장이 없다: 공정한 비트 하나를 10번 복제하면 각 시행은 공정해도 P(앞면 >= 9) = 1/2
assert F(sum(sum([b] * 10) >= 9 for b in (0, 1)), 2) == F(1, 2)
assert sum(comb(10, k) for k in (9, 10)) / 2**10 < 0.05
assert F(sum(sum(s) >= 9 for s in product((0, 1), repeat=10)), 2**10) == F(11, 1024) == tail(10, 9)

# 이론 1: 양측 p-값은 대칭인 귀무분포에서 관측값이 있는 쪽(작은 쪽) 꼬리의 2배. 단측은 미리 정한 방향의 꼬리: 앞면 9번에서 반대 방향 단측은 1023/1024
# 같은 60%라도 n에 따라 p-값이 크게 다르다
two = lambda n, k: 2 * tail(n, k)
assert two(10, 9) == F(11, 512) and round(float(two(10, 6)), 3) == 0.754 and two(1000, 600) < F(1, 10**6)
assert 1 - tail(10, 10) == F(1023, 1024) and two(10, 9) == 2 * min(tail(10, 9), 1 - tail(10, 9))
# k = n/2이면 2배 규칙이 1을 넘는다(양측 p-값은 1)
assert 2 * tail(10, 5) > 1
# 방향을 데이터를 보고 고르면 단측 α=0.05의 1종 오류가 두 배 가까이 된다(n=100): 정확한 계산
c1 = next(c for c in range(51, 102) if tail(100, c) <= F(5, 100))  # 단측 기각선(앞면 59 이상)
assert c1 == 59 and 0.088 < float(2 * tail(100, c1)) < 0.089
# 효과가 1%p인데 표본이 크면 양측 p-값이 0.05 아래(n=10000, 앞면 5100)
assert 0.046 < float(two(10_000, 5_100)) < 0.047

# 이론 2: 이산 분포에서 1종 오류 확률은 α 이하이고 α보다 작을 수 있다(아래 100회 동전 검정은 0.0352). 검정력은 n이 크면 커지는 경향이 있지만 한 칸 늘릴 때 줄 수 있다
c100, c400, c100b = critical(100, F(5, 100)), critical(400, F(5, 100)), critical(100, F(1, 100))
assert (c100, c400, c100b) == (61, 221, 64)
size100 = reject_prob(100, F(1, 2), c100)
assert size100 <= F(5, 100) and round(float(size100), 4) == 0.0352 and size100 != F(5, 100)
pw100, pw400, pw100b = (float(reject_prob(n, F(3, 5), c)) for n, c in ((100, c100), (400, c400), (100, c100b)))
assert round(pw100, 4) == 0.4621 and round(pw400, 4) == 0.9762 and pw400 > pw100 > pw100b  # 이 예에서는 α를 낮추면(0.01) 검정력도 낮다
assert float(reject_prob(100, F(11, 20), c100)) < pw100  # 이 예에서는 효과가 작으면(0.55) 같은 n에서 검정력이 낮다
# 이산 검정이라 n을 늘려도 검정력이 줄 수 있다: n=10 -> 11이면 기각선 c가 9 -> 10으로 뛰어 검정력(앞면 확률 0.6)이 0.048 -> 0.031
c10, c11 = critical(10, F(5, 100)), critical(11, F(5, 100))
assert (c10, c11) == (9, 10)
assert round(float(reject_prob(10, F(3, 5), c10)), 3) == 0.048 and round(float(reject_prob(11, F(3, 5), c11)), 3) == 0.031
assert float(reject_prob(11, F(3, 5), c11)) < float(reject_prob(10, F(3, 5), c10))
# Q5: 같은 비율(51%)이 관측되면 n이 클수록 p-값이 작다(n = 100, 1000, 10000)
assert two(100, 51) > two(1_000, 510) > two(10_000, 5_100)
# p > α는 H0가 참이라는 증명이 아니다: n=10, 앞면 7번은 양측 p = 0.34이지만 앞면 확률 0.7이어도 기각 확률은 약 0.15
assert round(float(two(10, 7)), 2) == 0.34
assert round(float(reject_prob(10, F(7, 10), critical(10, F(5, 100)))), 2) == 0.15
# 다중 검정: 독립이고 모두 H0가 참이며 실제 1종 오류율이 정확히 0.05이면 20개 중 하나 이상 기각할 확률 1 - 0.95**20 = 0.64(연속 검정통계량)
assert round(1 - 0.95**20, 2) == 0.64
assert abs((rng.random((20_000, 20)) <= 0.05).any(axis=1).mean() - (1 - 0.95**20)) < 0.015
# 실제 오류율이 0.05 이하(이 강의의 동전 검정 0.0352)이면 0.64는 상한: 독립 20개를 적용하면 약 0.5116
assert round(float(1 - (1 - size100) ** 20), 4) == 0.5116 and 1 - (1 - size100) ** 20 < 1 - 0.95**20

# 이론 3: 순열검정. 3 대 3은 배정이 20개뿐이라 양측 p-값의 최솟값이 0.1: α=0.05에서는 절대 기각하지 못한다(1종 오류 0 <= α)
v = [1.0, 2.0, 4.0, 8.0, 16.0, 32.0]
ps = [sum(abs(sum(g) - (sum(v) - sum(g))) >= abs(sum(a) - (sum(v) - sum(a))) for g in combinations(v, 3)) / 20 for a in combinations(v, 3)]
assert min(ps) == 0.1
# 무작위로 섞은 p-값은 (count + 1)/(B + 1): 독립 같은 분포(교환 가능)이면 P(p <= α)는 α 이하이고, 이 예(8 대 8 양측, B=199)는 맞바꾼 배정끼리 동점이라 기각률이 약 0.0499로 α보다 조금 작다
rej = np.mean([perm_p(rng.normal(0, 1, 8), rng.normal(0, 1, 8), 199) <= 0.05 for _ in range(3_000)])
assert abs(rej - 0.05) < 0.02
# 귀무가설은 "평균이 같다"가 아니라 "교환 가능"이다: 평균은 같아도(0) 이 예(n=10·σ=5 대 n=40·σ=1)에서는 기각률이 α에서 크게 벗어난다
rej2 = np.mean([perm_p(rng.normal(0, 5, 10), rng.normal(0, 1, 40), 199) <= 0.05 for _ in range(1_000)])
assert 0.25 < rej2 < 0.37
# 그룹 안 복제는 교환 가능성을 깬다: 각 그룹이 독립인 공정한 비트 하나의 6회 복제이면 두 비트가 다를 때(확률 1/2) 정확한 순열 p = 2/924, 같으면 1이라 5%에서 50%를 기각
def exact_p(x, y):
    pool = x + y
    return F(sum(abs(2 * sum(g) - sum(pool)) >= abs(sum(x) - sum(y)) for g in combinations(pool, 6)), 924)


assert exact_p([0] * 6, [1] * 6) == F(2, 924) < F(5, 100) and exact_p([1] * 6, [1] * 6) == 1
# 몬테카를로 오차: 같은 데이터로 B=200씩 반복하면 p-값이 흔들리며 정확한 값 주위 sqrt(p(1-p)/B) 규모
a = np.array([78.0, 85, 90, 72, 88, 94])
b = np.array([70.0, 75, 82, 68, 80, 74])
vals = list(map(int, a)) + list(map(int, b))
exact = F(sum(abs(2 * sum(g) - sum(vals)) >= abs(sum(vals[:6]) - sum(vals[6:])) for g in combinations(vals, 6)), 924)
assert exact == F(1, 22)
runs = np.array([perm_p(a, b, 199) for _ in range(400)])
assert runs.std() > 0 and abs(runs.mean() - float(exact)) < 0.01 and 0.5 * sqrt(0.045 * 0.955 / 200) < runs.std() < 2 * sqrt(0.045 * 0.955 / 200)
# 순열 횟수가 B인데 극단값이 0번이면 p = 1/(B+1): Q4. 한 그룹이 전부 크면 정확한 p-값은 2/C(40, 20)
assert F(0 + 1, 999 + 1) == F(1, 1000) and F(2, comb(40, 20)) < F(1, 10**10)
hi, lo = np.arange(100, 120), np.arange(0, 20)
assert sum(abs(2 * rng.permutation(np.concatenate([hi, lo]))[:20].sum() - (hi.sum() + lo.sum())) >= hi.sum() - lo.sum() for _ in range(500)) == 0
# 짝지은 자료(같은 사람의 전후)에 독립 두 그룹 순열검정을 쓰면 이 예(1..8과 +0.5)에서는 모든 짝이 오르는데도 p-값이 크다: 짝 정보를 버린다
before = np.arange(1.0, 9.0)
assert perm_p(before, before + 0.5, 2_000) > 0.5

# Q1: 12강 복습. s > 0인 같은 표본에서는 신뢰수준이 높을수록(z 2.576 > 1.960) 구간이 넓다
assert NormalDist().inv_cdf(0.995) > NormalDist().inv_cdf(0.975)
print("quiz ok")
