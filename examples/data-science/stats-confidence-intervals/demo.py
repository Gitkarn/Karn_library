# 신뢰구간: 정규 근사 구간 x̄ ± z·s/√n, 커버리지 시뮬레이션, 부트스트랩과 그 한계
from statistics import NormalDist

import numpy as np

z = NormalDist().inv_cdf(0.975)  # 95% 양측 구간의 z: 표준정규에서 위쪽 꼬리가 2.5%인 값
print(f"{z:.3f}")

scores = 55 + (np.arange(40) * 17) % 41  # 시험 점수 40개(코드로 만든 표)
n = scores.size
mean, s = scores.mean(), scores.std(ddof=1)  # 표본표준편차는 ddof=1
se = s / np.sqrt(n)  # 11강의 표준오차 σ/√n에서 σ 대신 s
print(f"{mean:.2f} {s:.2f} {se:.2f}")
print(f"[{mean - z * se:.2f}, {mean + z * se:.2f}]")

rng = np.random.default_rng(12)  # 값은 찍지 않고 허용 오차 안인지만 본다(같은 시드의 값은 같은 환경·호출 순서·인자일 때만 같다고 기대한다)


def coverage(draw, n, mu, reps=10_000, sigma=None):  # 구간 reps개 중 mu를 덮는 비율. sigma를 주면 s 대신 쓴다
    x = draw((reps, n))
    sd = x.std(axis=1, ddof=1) if sigma is None else sigma
    half = z * sd / np.sqrt(n)
    m = x.mean(axis=1)
    return ((m - half <= mu) & (mu <= m + half)).mean()


normal = lambda size: rng.normal(50, 10, size)  # 모평균 50, 모표준편차 10
print(abs(coverage(normal, 100, 50) - 0.95) < 0.015)  # 정규 모집단, n=100: 약 95%
print(0.85 < coverage(normal, 5, 50) < 0.91)  # n=5에서 s로 바꾸면 95%에 못 미친다
print(abs(coverage(normal, 5, 50, sigma=10) - 0.95) < 0.015)  # 정규 모집단에서 σ를 알면 n=5도 95%
print(0.89 < coverage(lambda size: rng.exponential(1.0, size), 30, 1.0) < 0.94)  # 치우친 모집단 n=30도 못 미친다

B = 2_000
boot = rng.choice(scores, size=(B, n), replace=True).mean(axis=1)  # 표본에서 복원추출한 재표본 B개의 평균
lo, hi = np.percentile(boot, [2.5, 97.5])
print(abs(lo - (mean - z * se)) < 1 and abs(hi - (mean + z * se)) < 1)  # 이 표본에서는 공식과 비슷하다

hits = 0
for _ in range(200):  # 한계: U(0, 10) 표본의 최댓값에 대한 부트스트랩 구간은 모집단 최댓값 10을 덮지 못한다
    x = rng.uniform(0, 10, size=50)
    top = rng.choice(x, size=(500, 50), replace=True).max(axis=1)  # 재표본의 최댓값은 x.max() 이하
    hits += np.percentile(top, 97.5) >= 10
print(hits)
