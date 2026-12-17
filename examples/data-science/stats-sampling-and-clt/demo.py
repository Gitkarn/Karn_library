# 표본평균의 분포: 가능한 표본을 모두 세는 정확한 계산, 표준오차, 중심극한정리·큰 수의 법칙 시뮬레이션
from fractions import Fraction as F
from itertools import combinations, product

import numpy as np

pop = range(1, 11)  # 유한 모집단(N = 10)
mu = F(sum(pop), 10)
var = sum((x - mu) ** 2 for x in pop) / 10  # 모분산은 N으로 나눈다(ddof=0)
print(mu, var)


def mean_var(samples):  # 표본이 모두 같은 확률일 때, 표본평균의 평균과 분산을 정확히 센다
    means = [F(sum(s), len(s)) for s in samples]
    m = sum(means) / len(means)
    return m, sum((x - m) ** 2 for x in means) / len(means)


for n in (1, 2, 3):
    rep = mean_var(product(pop, repeat=n))  # 복원추출: 순서 있는 표본 N**n개
    norep = mean_var(combinations(pop, n))  # 비복원추출: 크기 n 부분집합 전부
    print(n, rep[0] == mu, rep[1] == var / n, norep[0] == mu, norep[1] == var / n * F(10 - n, 10 - 1))

rng = np.random.default_rng(2025)  # 같은 시드의 값은 같은 NumPy 빌드·환경에서 같은 호출 순서·인자일 때만 같다고 기대한다. 값은 찍지 않는다
samples = rng.normal(50, 10, size=(20_000, 25))  # 평균 50, 표준편차 10인 모집단에서 크기 25 표본 20000개
print(abs(samples.std(axis=1, ddof=1).mean() - 10) < 0.3, abs(samples.mean(axis=1).std() - 10 / 5) < 0.08)  # 표준편차 10 vs 표준오차 10/√25

reps = 20_000
gaps, tails30 = [], None  # 위쪽 꼬리와 아래쪽 꼬리의 차이: 정규분포라면 0
for n in (1, 10, 30, 200):  # 모집단: 평균 1, 표준편차 1인 지수분포(오른쪽으로 길게 치우침)
    means = rng.exponential(1.0, size=(reps, n)).mean(axis=1)  # 크기 n 표본 reps개의 평균
    se = 1 / np.sqrt(n)  # 표준오차 σ/√n
    z = (means - 1) / se
    print(n, abs(means.mean() - 1) < 6 * se / np.sqrt(reps), abs(means.std() / se - 1) < 0.07)  # 평균의 평균은 μ, 흩어짐은 σ/√n
    lo, hi = (z < -2).mean(), (z > 2).mean()  # 정규분포라면 둘 다 약 0.0228
    gaps.append(hi - lo)
    if n == 30:
        tails30 = (lo, hi)
print(all(a > b for a, b in zip(gaps, gaps[1:])), tails30[0] < 0.0228 < tails30[1])  # 이 모집단에서는 꼬리 비대칭이 n과 함께 줄지만 n=30에서도 남는다

x = rng.exponential(1.0, size=100_000)
print(abs(np.cumsum(x)[-1] / x.size - 1) < 0.05, x.max() > 6)  # 큰 수의 법칙: 평균이 μ 근처. 표본 자체는 여전히 길게 치우침
