# 확률분포: 이항분포(PMF·평균·분산), 복원 없는 추출, 연속의 밀도, 정규분포 CDF(math.erf), 시뮬레이션
from fractions import Fraction as F
from math import comb, erf, sqrt

import numpy as np


def binom_pmf(k, n, p):  # 독립·같은 p·고정 n일 때만 맞는 식
    return comb(n, k) * p**k * (1 - p) ** (n - k)


def phi(z):  # 표준정규의 누적분포 Φ(z) = (1 + erf(z/√2)) / 2
    return (1 + erf(z / sqrt(2))) / 2


def moments(pmf):  # 이산 분포의 평균과 분산(정의대로)
    m = sum(k * q for k, q in enumerate(pmf))
    return m, sum((k - m) ** 2 * q for k, q in enumerate(pmf))


n, p = 10, F(3, 10)  # F로 계산하면 정확한 분수가 나온다
pmf = [binom_pmf(k, n, p) for k in range(n + 1)]
print(sum(pmf), moments(pmf) == (n * p, n * p * (1 - p)))

# 빨간 공 3개·흰 공 7개 상자에서 복원 없이 3개: 독립이 아니라 이항분포가 아니다
hyp = [F(comb(3, k) * comb(7, 3 - k), comb(10, 3)) for k in range(4)]
print(sum(hyp), *moments(hyp), 3 * F(3, 10) * F(7, 10))  # 평균은 np와 같지만 분산은 다르다
print(hyp[3], F(3, 10) ** 3)  # 세 개 모두 빨강: 이항식과 다르다

density = 1 / F(1, 2)  # [0, 0.5]에서 균등한 연속 확률변수의 밀도는 1/0.5 = 2: 확률이 아니다
print(density, (F(1, 4) - F(1, 4)) * density, (F(3, 10) - F(1, 10)) * density)  # 밀도, P(X=0.25), P(0.1≤X≤0.3)

print([round(phi(k) - phi(-k), 4) for k in (1, 2, 3)])  # 정규분포에서 평균±1σ, 2σ, 3σ 안의 확률
print([round(1 - 1 / k**2, 4) for k in (2, 3)])  # 분포를 모를 때의 체비쇼프 하한 1 - 1/k²(k > 1)
print(round(2 / sqrt(12), 4), min(1.0, 4 / sqrt(12)))  # [0, 1] 균등분포: 1σ 안, 2σ 안의 확률(정규의 68·95와 다르다)

rng = np.random.default_rng(2025)  # 같은 시드의 값은 같은 NumPy 빌드·환경에서 같은 호출 순서·인자일 때만 같다고 기대한다. 값은 찍지 않는다
x = rng.binomial(10, 0.3, size=100_000)  # 인자 순서: (시행 수 n, 성공확률 p)
print(x.min() >= 0 and x.max() <= 10, abs(x.mean() - 3) < 0.03, abs(x.var() - 2.1) < 0.05)
y = rng.normal(100, 15, size=100_000)  # 평균 100, 표준편차 15(분산 225가 아니다)
print(abs(y.std() - 15) < 0.3, abs((abs(y - 100) < 15).mean() - (phi(1) - phi(-1))) < 0.01)
