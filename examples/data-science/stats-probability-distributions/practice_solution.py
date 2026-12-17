from math import comb, erf, sqrt

import numpy as np

rng = np.random.default_rng(3)


def phi(z):  # 표준정규의 누적분포
    return (1 + erf(z / sqrt(2))) / 2


pmf = [comb(5, k) * 0.4**k * 0.6 ** (5 - k) for k in range(6)]
print(abs(sum(pmf) - 1) < 1e-12, abs(sum(k * q for k, q in enumerate(pmf)) - 5 * 0.4) < 1e-12)

mid = phi((80 - 70) / 10) - phi((60 - 70) / 10)  # 표준화한 구간의 넓이: z가 -1~1
tail = 1 - phi((85 - 70) / 10)  # z ≥ 1.5의 오른쪽 꼬리
print(f"{mid:.4f} {tail:.4f}")

print(abs(rng.binomial(5, 0.4, size=100_000).mean() - 2) < 0.03)  # 값은 찍지 않고 이론값 np = 2 근처인지만 본다
print(abs((rng.normal(70, 10, size=100_000) >= 85).mean() - tail) < 0.01)  # 도전: 시뮬레이션 비율이 이론값 근처
