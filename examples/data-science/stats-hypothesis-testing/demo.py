# 가설검정: 정확한 p-값(동전), 1종 오류와 검정력(정확한 계산), 순열검정(정확한 열거와 NumPy 시뮬레이션)
from fractions import Fraction as F
from itertools import combinations
from math import comb

import numpy as np

# 1. p-값: 동전 10번 중 앞면 9번. H0: 시행이 서로 독립이고 앞면 확률이 1/2(공정한 동전). 독립이 보장되지 않으면 이 이항 계산이 맞는다는 보장이 없다(공정한 비트 하나를 10번 복제하면 P(앞면 >= 9) = 1/2)
tail = F(sum(comb(10, k) for k in (9, 10)), 2**10)  # 단측: P(앞면 >= 9 | H0). 대립가설은 "앞면이 더 잘 나온다"
print(tail, 2 * tail)  # 양측은 대칭인 귀무분포에서 관측값이 있는 쪽(작은 쪽) 꼬리의 2배(앞면 >= 9 또는 <= 1)


def two_sided(n, k):  # H0: 앞면 확률 1/2, 앞면 k번(k > n/2)이 나왔을 때 양측 p-값
    return F(2 * sum(comb(n, j) for j in range(k, n + 1)), 2**n)


print(f"{float(two_sided(10, 6)):.3f}", two_sided(1000, 600) < F(1, 10**6))  # 앞면 비율은 둘 다 60%인데 p-값은 n에 따라 크게 다르다


# 2. 1종 오류와 검정력: 앞면이 c번 이상이거나 n-c번 이하이면 H0를 기각하는 규칙
def critical(n, alpha):  # H0 아래 기각 확률이 alpha 이하가 되는 가장 작은 c
    return next(c for c in range(n // 2 + 1, n + 2) if 2 * sum(comb(n, k) for k in range(c, n + 1)) / 2**n <= alpha)


def reject_prob(n, p, c):  # 실제 앞면 확률이 p일 때 기각할 확률(정확한 계산)
    return float(sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1) if k >= c or k <= n - c))


for n, alpha in ((100, 0.05), (400, 0.05), (100, 0.01)):
    c = critical(n, alpha)
    size, power = reject_prob(n, F(1, 2), c), reject_prob(n, F(3, 5), c)  # H0가 참일 때, 앞면 확률이 0.6일 때
    print(n, alpha, c, size <= alpha, f"{size:.4f} {power:.4f}")

# 3. 순열검정: 두 그룹(독립, 크기 6과 6)의 점수. H0: 그룹 라벨은 점수와 무관(점수가 교환 가능)
a = [78, 85, 90, 72, 88, 94]
b = [70, 75, 82, 68, 80, 74]
pooled, total = a + b, sum(a + b)
obs = abs(sum(a) - sum(b))  # 크기가 같아 합의 차가 평균 차에 비례한다. 정수라 소수 비교 오차가 없다
count = sum(abs(2 * sum(g) - total) >= obs for g in combinations(pooled, 6))  # 가능한 라벨 배정 924개를 모두 센다
exact = F(count, comb(12, 6))
print(count, exact)  # 관측한 배정 자신도 센 값이다. 동점이 없으면 양측 p-값의 최솟값은 2/924(양 극단 배정 둘)

rng = np.random.default_rng(13)  # 같은 시드의 값은 같은 환경·호출 순서·인자일 때만 같다고 기대한다. 값은 찍지 않는다
B = 10_000
hits = sum(abs(2 * rng.permutation(pooled)[:6].sum() - total) >= obs for _ in range(B))  # 점수를 섞어 앞 6개를 a로 본다
p_mc = (hits + 1) / (B + 1)  # +1: 관측한 배정도 순열 하나라서 p-값이 0이 될 수 없다
print(abs(p_mc - float(exact)) < 0.02)  # 몬테카를로 오차는 대략 sqrt(p(1-p)/B) 이하 규모

hi, lo = list(range(100, 120)), list(range(0, 20))  # 한 그룹이 전부 크다: 정확한 양측 p-값은 2/C(40, 20)으로 약 1e-11
tot, ob = sum(hi + lo), sum(hi) - sum(lo)
zero = sum(abs(2 * rng.permutation(hi + lo)[:20].sum() - tot) >= ob for _ in range(1_000))  # 거의 확실히 0번
print(F(zero + 1, 1_000 + 1))  # 센 값이 0이어도 p-값은 1/1001 이상
