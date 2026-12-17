# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 난수는 값을 단언하지 않고 비율을 이론값과의 넉넉한 허용 오차로만 확인한다(같은 시드의 값은 NumPy 빌드·환경이 다르면 같다는 보장이 없다).
from fractions import Fraction as F
from itertools import product
from math import comb
from statistics import NormalDist

import numpy as np

nd = NormalDist()
rng = np.random.default_rng(21)


def cover(x, mu, z=1.96, sigma=None):  # 행마다 x̄ ± z·s/√n 구간을 만들어 mu를 덮는 비율(sigma를 주면 s 대신 쓴다)
    n = x.shape[1]
    half = z * (x.std(axis=1, ddof=1) if sigma is None else sigma) / np.sqrt(n)
    m = x.mean(axis=1)
    return ((m - half <= mu) & (mu <= m + half)).mean()


# 예측 문제: 정규 모집단이라도 n=5에서 s를 쓰면 0.94를 넘지 못한다(약 0.88)
x = np.random.default_rng(0).normal(50, 10, size=(10_000, 5))
m, half = x.mean(axis=1), 1.96 * x.std(axis=1, ddof=1) / np.sqrt(5)
assert not (((m - half <= 50) & (50 <= m + half)).mean() > 0.94)

# 이론 1: z 값과 정확한 정규 모집단·σ 기지 구간
assert [round(nd.inv_cdf(p), 3) for p in (0.95, 0.975, 0.995)] == [1.645, 1.960, 2.576]
assert abs(2 * nd.cdf(1.96) - 1 - 0.95) < 1e-5  # 1.96은 반올림 값이라 정확히 0.95는 아니다
assert abs(cover(rng.normal(50, 10, (20_000, 5)), 50, sigma=10) - 0.95) < 0.01  # 정규 모집단, σ 기지: n=5도 95%
assert abs(cover(rng.normal(50, 10, (20_000, 100)), 50) - 0.945) < 0.01  # 정규 모집단, n=100, s 사용: 이론 약 0.945
assert abs(cover(rng.normal(50, 10, (20_000, 30)), 50) - 0.94) < 0.01  # 정규 모집단, n=30, s 사용: 이론 약 0.9403
assert 0.86 < cover(rng.normal(50, 10, (20_000, 5)), 50) < 0.90  # 정규 모집단, n=5, s 사용: 약 0.88
assert 0.90 < cover(rng.exponential(1.0, (20_000, 30)), 1.0) < 0.935  # 지수분포 n=30: 약 0.92
# 독립이 깨진 예: 값을 두 번씩 복제(n=100 중 서로 다른 값은 50개)하면 약 0.82
y = np.repeat(rng.normal(50, 10, (20_000, 50)), 2, axis=1)
assert 0.80 < cover(y, 50) < 0.86
# 폭: 독립 추출에서 s와 신뢰수준이 같으면 n을 4배로 할 때 절반, s > 0인 같은 표본에서 신뢰수준을 높이면 넓어진다
w = lambda n, p: 2 * nd.inv_cdf(p) * 10 / np.sqrt(n)  # 같은 σ를 둔 폭
assert w(400, 0.975) == w(100, 0.975) / 2 and w(100, 0.995) > w(100, 0.975)
assert round(w(400, 0.995) / w(100, 0.975), 2) == 0.66  # Q4
# 이론 1 흔한 오해: 이 예(정규, n=100)에서 구간 안에 든 관측값 비율은 95%보다 훨씬 작다. 대칭인 정규 근사 구간에서는 x̄가 중심이다
z = rng.normal(50, 10, (1_000, 100))
mm, hh = z.mean(axis=1), 1.96 * z.std(axis=1, ddof=1) / 10
inside = ((z >= (mm - hh)[:, None]) & (z <= (mm + hh)[:, None])).mean()
assert inside < 0.2 and np.all(mm - hh < mm) and np.all(mm < mm + hh)

# 표본이 바뀌면 s도 바뀐다: n이 4배인데 구간이 더 넓다. s = 0이면 신뢰수준과 무관하게 구간이 점이다
def width(v):
    return 2 * 1.96 * np.std(v, ddof=1) / np.sqrt(len(v))


assert width([0, 2, 0, 2, 0, 2, 0, 100]) > width([0, 2]) and width([5, 5, 5, 5]) == 0
# 백분위수 구간의 중심이 x̄와 같다는 보장은 없다: [0,0,0,0,10]의 재표본 3125개를 모두 열거하면 평균 2, 구간 [0, 6]
allm = [np.mean(r) for r in product([0, 0, 0, 0, 10], repeat=5)]
assert np.mean([0, 0, 0, 0, 10]) == 2 and list(np.percentile(allm, [2.5, 97.5])) == [0, 6]
# 반례: [0, 1]은 재표본 평균이 0, 0.5, 0.5, 1이라 구간 [0.0375, 0.9625]의 중심이 x̄ = 0.5와 같다
assert np.allclose(np.percentile([0, 0.5, 0.5, 1], [2.5, 97.5]), [0.0375, 0.9625])
# 소표본에서 백분위수 구간이 항상 낮게 덮는 것은 아니다: 공정 베르누이 n=6의 정확한 커버리지는 31/32(0.97)
cov = F(0)
for k in range(1, 6):  # k=0, 6은 구간이 한 점이라 0.5를 덮지 못한다(확률 2/64)
    counts = [comb(6, j) * k**j * (6 - k) ** (6 - j) for j in range(7)]
    lo_k, hi_k = np.percentile(np.repeat(np.arange(7) / 6, counts), [2.5, 97.5])
    cov += F(comb(6, k), 64) * (lo_k <= 0.5 <= hi_k)
assert cov == F(31, 32)

# 이론 2: 반복하면 구간은 움직이고 모수는 고정. 계산된 구간 하나는 덮거나 못 덮는 둘 중 하나
x = rng.normal(50, 10, (5_000, 100))
lo, hi = x.mean(axis=1) - 1.96 * x.std(axis=1, ddof=1) / 10, x.mean(axis=1) + 1.96 * x.std(axis=1, ddof=1) / 10
hit = (lo <= 50) & (50 <= hi)
assert hit.dtype == bool and 0.93 < hit.mean() < 0.97 and not hit.all() and hit.any() and lo.std() > 0

# 이론 3: 부트스트랩. 정규 모집단 n=5에서 백분위수 구간의 커버리지는 약 0.85(0.90 미만)
c = 0
for _ in range(1_000):
    s5 = rng.normal(50, 10, 5)
    b = rng.choice(s5, size=(500, 5), replace=True).mean(axis=1)
    lo5, hi5 = np.percentile(b, [2.5, 97.5])
    c += lo5 <= 50 <= hi5
assert 0.78 < c / 1_000 < 0.90
# 종속(값을 두 번씩 복제): 독립을 가정한 재표본 구간도 약 0.82
c = 0
for _ in range(1_000):
    d = np.repeat(rng.normal(50, 10, 50), 2)
    lo5, hi5 = np.percentile(rng.choice(d, size=(500, 100), replace=True).mean(axis=1), [2.5, 97.5])
    c += lo5 <= 50 <= hi5
assert 0.75 < c / 1_000 < 0.87
# 최댓값: U(0, 10)에서는 재표본의 최댓값이 표본 최댓값 이하이고 표본 최댓값이 확률 1로 10 미만이라 구간이 10을 덮지 못한다
for _ in range(300):
    u = rng.uniform(0, 10, 50)
    top = rng.choice(u, size=(200, 50), replace=True).max(axis=1)
    assert top.max() <= u.max() < 10 and np.percentile(top, 97.5) < 10
# 이산 모집단은 다르다: 공정 베르누이 n=10의 표본 최댓값 구간은 k=0(확률 1/1024)만 빼고 모집단 최댓값 1을 덮어 1023/1024
assert all(1 - (1 - k / 10) ** 10 > 0.025 for k in range(1, 11))
# 부트스트랩 구간은 표본이 같으면 같은 정보: 재표본의 값 집합은 표본의 부분집합
base = np.array([3, 5, 8, 13])
assert set(rng.choice(base, size=(100, 4), replace=True).ravel()) <= set(base.tolist())

# Q1: 11강 복습. 독립 추출, σ=20: n=100이면 2, 400이면 1
assert 20 / np.sqrt(100) == 2 and 20 / np.sqrt(400) == 1
print("quiz ok")
