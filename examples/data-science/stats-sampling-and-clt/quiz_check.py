# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 난수는 값을 단언하지 않고 평균·퍼짐·비율을 이론값과의 넉넉한 허용 오차로만 확인한다(같은 시드의 값은 NumPy 빌드·환경이 다르면 같다는 보장이 없다).
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, erf, exp, lgamma, log, sqrt

import numpy as np

SEED = 11
rng = np.random.default_rng(SEED)


def gamma_cdf(x, n):  # 표준 지수분포 n개의 합(감마분포)의 누적확률: 푸아송 합으로 정확히 계산
    return 1 - sum(exp(-x + k * log(x) - lgamma(k + 1)) for k in range(n)) if x > 0 else 0.0


# 예측 문제: 크기 25 표본평균들의 표준편차는 10/√25 = 2
assert round(np.random.default_rng(0).normal(50, 10, size=(5_000, 25)).mean(axis=1).std()) == 2

# Q1: 10강 복습: scale은 표준편차라서 분산은 225
y = rng.normal(100, 15, size=100_000)
assert abs(y.std() - 15) < 0.3 and abs(y.var() - 225) < 6

# 이론 1: 표본평균의 평균은 n과 무관하게 μ(복원·비복원 모두), 표준오차 공식은 독립이 필요하다
pop, N = range(1, 11), 10
mu = F(sum(pop), N)
var = sum((x - mu) ** 2 for x in pop) / N  # 모분산(N으로 나눔)


def mean_var(samples):
    means = [F(sum(s), len(s)) for s in samples]
    m = sum(means) / len(means)
    return m, sum((x - m) ** 2 for x in means) / len(means)


for n in range(1, 6):
    rep, norep = mean_var(product(pop, repeat=n)), mean_var(combinations(pop, n))
    assert rep == (mu, var / n) and norep == (mu, var / n * F(N - n, N - 1))
    assert (norep[1] == var / n) == (n == 1)  # 비복원은 n >= 2부터 σ²/n이 아니다(Q5)
assert round(997 / 999, 3) == 0.998  # N=1000, n=3이면 보정 계수 (N-n)/(N-1)은 약 0.998
# 무작위가 아닌 표본(가장 큰 세 값만 고름)은 평균이 μ가 아니다
assert mean_var([(8, 9, 10)])[0] == 9 != mu
# 독립이 깨지면 표준오차 공식은 보장이 없다: 한 값을 n번 복제하면 X̄ = X라서 분산은 σ²(σ²/n이 아니다)
assert mean_var((x,) * 4 for x in pop) == (mu, var) and var != var / 4
# 단순 무작위 비복원: 0~9에서 크기를 2에서 8로 키우면 표준오차는 절반이 아니라 1/4(독립 추출의 식이면 1/2)
pop10 = range(10)
sd_of = lambda n: mean_var(combinations(pop10, n))[1]
assert sd_of(8) / sd_of(2) == F(1, 16) and (F(1, 4)) ** 2 == F(1, 16) != F(1, 4)
# 모집단이 아무리 커도 한 값을 복제하면 분산은 σ²(표준오차 공식은 독립 추출의 식)
big = range(1000)
big_var = sum((x - F(999, 2)) ** 2 for x in big) / 1000
assert mean_var((x,) * 4 for x in big) == (F(999, 2), big_var) and big_var / 4 != big_var
# s(ddof=1)를 쓰는 추정: E[s²] = σ²N/(N-1)이고, 비복원의 분산 (σ²/n)(N-n)/(N-1) = (E[s²]/n)(N-n)/N
subs = list(combinations(pop, 3))
es2 = sum(sum((v - F(sum(s), 3)) ** 2 for v in s) / 2 for s in subs) / len(subs)  # 표본 분산(ddof=1)의 평균
assert es2 == var * F(N, N - 1) and es2 / 3 * F(N - 3, N) == var / 3 * F(N - 3, N - 1) == mean_var(subs)[1]
# 분산이 0인 상수 모집단은 표준화 (X̄ - μ)/(σ/√n)가 0으로 나눈다
try:
    F(0) / F(0)
except ZeroDivisionError:
    pass
else:
    raise AssertionError
# 표준오차: σ=12이면 n=36에서 2, n=144에서 1(4배 늘리면 절반)(Q2)
assert 12 / sqrt(36) == 2 and 12 / sqrt(144) == 1
assert abs(rng.normal(0, 12, size=(20_000, 36)).mean(axis=1).std() - 2) < 0.05
assert abs(rng.normal(0, 12, size=(20_000, 144)).mean(axis=1).std() - 1) < 0.03
# σ를 모르면 s/√n(ddof=1)로 추정한다
a = np.array([4.0, 6.0, 5.0, 9.0])
assert np.isclose(a.std(ddof=1) / sqrt(a.size), sqrt(sum((v - a.mean()) ** 2 for v in a) / 3) / 2)

# 이론 2: 정규 모집단이면 모든 n에서 표본평균이 정규(꼬리 확률 0.05), 표본평균의 왜도는 모집단 왜도 / √n
for n in (1, 3):
    zz = rng.normal(0, 1, size=(100_000, n)).mean(axis=1) * sqrt(n)
    assert abs((abs(zz) > 1.96).mean() - 0.05) < 0.01
q = F(1, 10)  # 성공확률 0.1인 0/1 모집단: 왜도 (1-2q)/√(q(1-q)) = 8/3
skew_pop = float((1 - 2 * q) / sqrt(q * (1 - q)))
for n in (3, 12):  # n개의 합은 이항분포라서 정확한 확률로 표본평균의 왜도를 구한다
    pmf = [float(comb(n, k) * q**k * (1 - q) ** (n - k)) for k in range(n + 1)]
    m = sum(k * w for k, w in enumerate(pmf))
    sd = sqrt(sum((k - m) ** 2 * w for k, w in enumerate(pmf)))
    skew = sum((k - m) ** 3 * w for k, w in enumerate(pmf)) / sd**3  # 합과 평균은 왜도가 같다
    assert abs(skew * sqrt(n) - skew_pop) < 1e-12
# 지수분포 표본평균 = 감마분포: 왜도 2/√n, n=30에서도 0.37이고 꼬리가 비대칭(정규는 0.0228씩)(Q3)
assert round(2 / sqrt(30), 2) == 0.37
lo30, hi30 = gamma_cdf(30 - 2 * sqrt(30), 30), 1 - gamma_cdf(30 + 2 * sqrt(30), 30)
assert (round(lo30, 4), round(hi30, 4)) == (0.0122, 0.0316)
z = (rng.exponential(1.0, size=(200_000, 30)).mean(axis=1) - 1) * sqrt(30)  # 시뮬레이션이 정확한 값과 맞는다
assert abs((z < -2).mean() - lo30) < 0.003 and abs((z > 2).mean() - hi30) < 0.004
# 독립이 없으면 이 두 결론이 보장되지 않는다(전체 복제 예에서는 둘 다 성립하지 않는다): 공정한 베르누이 값 하나를 n번 복제해 평균 내면 평균은 처음 값 그대로(분산 1/4, n과 무관)
for n in (1, 100):
    cp = [F(sum((b,) * n), n) for b in (0, 1)]  # 두 결과 0, 1 각각 확률 1/2
    assert cp == [0, 1] and sum(c * F(1, 2) for c in cp) == F(1, 2) and sum((c - F(1, 2)) ** 2 * F(1, 2) for c in cp) == F(1, 4)
# 3차 모멘트가 유한하면 지수분포(왜도 2) 표본평균의 왜도 2/√30 ≈ 0.37이고, 정규 CDF와의 최대 차이는 약 0.024
cdf_gap = max(abs(gamma_cdf(30 + zz * sqrt(30), 30) - (1 + erf(zz / sqrt(2))) / 2) for zz in np.arange(-5.4, 8, 0.01))
assert 0.02 < cdf_gap < 0.03
# 치우침이 없어도 느릴 수 있다(일반적으로 "치우칠수록 느리다"는 아니다): 0에 0.99, ±1에 0.005씩인 대칭 모집단은 왜도 0이지만
# 30개 평균이 0일 확률이 0.99**30 이상이라 CDF가 크게 뛰고 정규 CDF와의 최대 차이가 0.3698 이상이다
assert 0.99**30 > 0.7397 and 0.99**30 / 2 > 0.3698 > cdf_gap
# 분산이 무한한 표준 코시분포: 표본평균이 한 관측과 같은 분포라 n을 키워도 퍼짐(사분위 범위 ≈ 2)이 줄지 않는다
iqr = lambda v: np.subtract(*np.percentile(v, [75, 25]))
c1, c2 = rng.standard_cauchy(size=(4_000, 10)).mean(axis=1), rng.standard_cauchy(size=(4_000, 1_000)).mean(axis=1)
assert 0.85 < iqr(c1) / iqr(c2) < 1.15 and abs(iqr(c2) - 2) < 0.3

# 이론 3: 큰 수의 법칙은 평균이 μ로 모이지만 합 X1+…+Xn의 μ와의 차이(표준편차 σ√n)는 오히려 커진다(Q4)
s_small = rng.exponential(1.0, size=(4_000, 100)).sum(axis=1) - 100
s_large = rng.gamma(10_000, 1.0, size=4_000) - 10_000  # 지수분포 10000개의 합과 같은 분포(감마)로 메모리를 아낀다
assert 8 < s_large.std() / s_small.std() < 12 and abs(s_large.mean() / 10_000) < 0.05  # 비율 약 10, 평균 편차는 작다
means = rng.exponential(1.0, size=(4_000, 100))
assert abs(means.mean() - 1) < 0.01 and abs(rng.exponential(1.0, size=100_000).mean() - 1) < 0.05
x = rng.exponential(1.0, size=100_000)
assert x.max() > 6 and x.mean() != 1  # 표본은 여전히 오른쪽으로 길고 표본평균이 μ와 정확히 같지는 않다
print("quiz ok")
