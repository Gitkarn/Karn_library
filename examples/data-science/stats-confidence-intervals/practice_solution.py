from statistics import NormalDist

import numpy as np

scores = np.array([62, 71, 68, 75, 80, 59, 66, 73, 77, 84, 70, 65, 79, 72, 88, 61, 74, 69, 76, 82, 67, 78, 71, 63, 85])
rng = np.random.default_rng(7)

n, mean, s = scores.size, scores.mean(), scores.std(ddof=1)  # 표본이므로 ddof=1
half95 = NormalDist().inv_cdf(0.975) * s / np.sqrt(n)
print(f"{mean:.2f} {s:.2f} [{mean - half95:.2f}, {mean + half95:.2f}]")
half99 = NormalDist().inv_cdf(0.995) * s / np.sqrt(n)
print(half99 > half95)  # s > 0인 같은 표본에서는 신뢰수준이 높을수록 넓다

x = rng.normal(50, 10, size=(20_000, 30))
m, half = x.mean(axis=1), 1.96 * x.std(axis=1, ddof=1) / np.sqrt(30)
print(abs(((m - half <= 50) & (50 <= m + half)).mean() - 0.94) < 0.015)  # 이론 커버리지(t 분포) 약 0.9403 기준, 표준오차 0.0017의 약 9배 여유. 값은 찍지 않는다

lo, hi = np.percentile(rng.choice(scores, size=(2_000, n), replace=True).mean(axis=1), [2.5, 97.5])  # 도전
print(abs((hi - lo) - 2 * half95) < 1)
