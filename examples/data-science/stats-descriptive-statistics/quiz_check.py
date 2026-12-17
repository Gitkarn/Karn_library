# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 난수는 값을 단언하지 않고 평균 같은 성질을 넉넉한 허용 오차로만 확인한다(같은 시드의 값은 NumPy 빌드·환경이 다르면 같다는 보장이 없다).
import statistics
import warnings
from itertools import product

import numpy as np

x = np.array([60, 70, 70, 80, 90, 100])
data = x.tolist()


def warned(fn):
    """fn()의 결과와 RuntimeWarning 개수를 돌려준다(경고가 stderr로 새지 않게 잡는다)."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        out = fn()
    return out, sum(issubclass(w.category, RuntimeWarning) for w in caught)


# Q1: 5강 복습(같은 시드·같은 호출 순서와 인자면 같은 값. 호출 순서나 인자가 달라지면 달라질 수 있고 일치는 보장되지 않는다: 예로 random()을 한 번 더 부르면 달라진다)
assert np.array_equal(np.random.default_rng(5).random(3), np.random.default_rng(5).random(3))
r1, r2 = np.random.default_rng(5), np.random.default_rng(5)
r1.random()
assert not np.array_equal(r1.random(3), r2.random(3))

# 중심: 정수 입력도 mean·median은 float, sum은 정수, //는 버림
assert x.mean().dtype.kind == "f" and np.median(x).dtype.kind == "f" and x.sum().dtype.kind == "i"
assert x.sum() // x.size == 78 and abs(x.mean() - 78.3333) < 1e-3 and -7 // 2 == -4 and np.array([-7]) // 2 == [-4]  # //는 내림
assert np.median(x) == 75.0 and 75 not in x          # 짝수 개: 중앙값이 데이터에 없다
assert np.median(np.array([1, 2, 3, 100])) == 2.5 and np.array([1, 2, 3, 100]).mean() == 26.5  # 예측 문제
assert statistics.multimode([1, 1, 2, 2, 3]) == [1, 2] and statistics.multimode([1, 2, 3]) == [1, 2, 3]  # 최빈값 여럿
v, c = np.unique(np.array([1, 1, 2, 2, 3]), return_counts=True)
assert v[c == c.max()].tolist() == [1, 2]
mean, nwarn = warned(lambda: np.mean(np.array([])))  # 빈 배열 평균
assert np.isnan(mean) and nwarn >= 1
try:
    statistics.mean([])
except statistics.StatisticsError:
    pass
else:
    raise AssertionError

# 평균 > 중앙값이어도 왜도(모멘트 정의)가 음수일 수 있다
s = np.array([0, 1, 1, 2, 2])
assert s.mean() > np.median(s) and ((s - s.mean()) ** 3).mean() < 0

# ddof: NumPy 기본 0, statistics는 pvariance(0)·variance(1)
assert np.isclose(x.var(), statistics.pvariance(data)) and np.isclose(x.var(ddof=1), statistics.variance(data))
assert np.isclose(x.std(), statistics.pstdev(data)) and np.isclose(x.std(ddof=1), statistics.stdev(data))
assert not np.isclose(x.var(), statistics.variance(data))  # Q2: 같은 데이터에 다른 값
assert np.isclose(x.var(ddof=1), x.var() * x.size / (x.size - 1)) and np.isclose(x.std(), np.sqrt(x.var()))
nan1, nwarn = warned(lambda: np.var(np.array([5.0]), ddof=1))
assert np.isnan(nan1) and nwarn >= 1 and np.var(np.array([5.0])) == 0.0  # 하나뿐이면 ddof=1은 nan
# s²(ddof=1)의 평균은 σ²이지만 s의 평균은 σ보다 작다(표준정규 표본 2개씩 20만 번, σ=1)
g = np.random.default_rng(7).normal(size=(200_000, 2))
assert abs(g.var(axis=1, ddof=1).mean() - 1) < 0.03          # 불편: 1 근처
assert abs(g.std(axis=1, ddof=1).mean() - np.sqrt(2 / np.pi)) < 0.02 and g.std(axis=1, ddof=1).mean() < 0.9  # s의 평균은 약 0.80
assert abs(g.var(axis=1, ddof=0).mean() - 0.5) < 0.03        # ddof=0은 평균적으로 σ²보다 작다(편향)

# 모집단의 모든 값이 같으면 모표준편차 0이라 표본 표준편차도 0(불편추정량이 아니라는 말은 모표준편차가 양수일 때)
# 표본만 같다고 모표준편차가 0은 아니다: 모집단 {5, 7}에서 뽑은 표본 [5, 5]의 표준편차는 0이지만 모표준편차는 1
assert np.std([5, 5], ddof=1) == 0 and np.std([5, 7]) == 1
assert np.std([5, 5], ddof=1) == 0 == statistics.stdev([5, 5]) and statistics.variance([5, 5]) == 0
try:
    statistics.variance([5])                                  # 표본 크기 2 이상이어야 ddof=1이 정의된다
except statistics.StatisticsError:
    pass
else:
    raise AssertionError

# 분위수: percentile은 0~100, quantile은 0~1, 기본 linear
y = np.arange(1, 9)
assert np.percentile(y, 25) == np.quantile(y, 0.25) == np.percentile(y, 25, method="linear") == 2.75  # Q3
assert np.percentile(y, 25, method="lower") == 2 and np.percentile(y, 25, method="higher") == 3
assert np.percentile(y, 25, method="nearest") == 3 and np.percentile(y, 25, method="midpoint") == 2.5
assert statistics.quantiles(data, n=4) != np.percentile(x, [25, 50, 75]).tolist()  # statistics 기본은 exclusive
assert statistics.quantiles(y.tolist(), n=4) == [2.25, 4.5, 6.75]
assert statistics.quantiles(y.tolist(), n=4, method="inclusive") == [2.75, 4.5, 6.25] == np.percentile(y, [25, 50, 75]).tolist()
assert np.percentile(y, 50) == np.median(y) == 4.5            # 기본 linear에서 Q2는 중앙값
assert np.quantile(y, 0.5, method="lower") == 4 != np.median(y)  # lower의 Q2는 중앙값이 아니다
iqr = lambda a, m: np.subtract(*np.percentile(a, [75, 25], method=m))
rng = np.random.default_rng(3)
for n in (2, 3, 7, 10, 50):                          # inclusive는 NumPy 기본(linear)과 같다(실수 데이터)
    r = rng.normal(size=n)
    assert np.allclose(statistics.quantiles(r.tolist(), n=4, method="inclusive"), np.percentile(r, [25, 50, 75]))
assert iqr(y, "linear") == 3.5 and iqr(y, "weibull") == 4.5 and iqr(y, "lower") == 4
assert np.percentile(x, 25) == 70.0 and np.percentile(x, 75) == 87.5 and 87.5 not in x  # linear는 데이터에 없는 값도 준다
assert set(np.percentile(x, [25, 75], method="lower").tolist()) <= set(data)  # lower는 데이터 값만

# 이상치: 값 하나가 Δ 변하면 평균은 Δ/N 이동, 중앙값은 같은 쪽에 머물면 그대로(Q4)
w = x.copy(); w[-1] = 1000
assert np.isclose(w.mean() - x.mean(), 900 / 6) and np.median(w) == 75.0 and abs(w.mean() - 228.33) < 0.01
w = x.copy(); w[0] = 1000                                      # 가장 작은 값을 가장 크게: 중앙값이 변한다
assert np.median(w) == 85.0
w = x.copy(); w[3] = 85                                        # 80은 중앙값(75)보다 크지만 가운데 두 값 중 하나라 바꾸면 중앙값이 변한다
assert np.median(w) == 77.5
# 가운데 값이 아닌 값을 가운데 값을 넘지 않게 바꾸면 중앙값은 그대로(길이 3~5, 값 0~3의 모든 경우)
for n in range(3, 6):
    for t in product(range(4), repeat=n):
        a = sorted(t)
        lo, hi = (n - 1) // 2, n // 2                           # 가운데 값의 위치(홀수 개이면 같다)
        for k in range(n):
            if lo <= k <= hi:
                continue
            for v in range(4):
                if (k > hi and v >= a[hi]) or (k < lo and v <= a[lo]):
                    b = a.copy(); b[k] = v
                    assert np.median(b) == np.median(a)

w = np.array([0, 0, 100, 100, 100]); v = w.copy(); v[2] = -1000   # 가운데를 넘나들면 중앙값이 크게 변한다
assert np.median(w) == 100 and np.median(v) == 0
assert np.var(np.full(3, 5)) == 0 and statistics.variance([5, 5, 5]) == 0   # 분산이 0이면 NumPy 기본과 statistics.variance가 같다
assert not np.isclose(((x - 70) / 10).mean(), 0)      # 알려진 모평균·모표준편차로 표준화하면 평균이 0이 아닐 수 있다

# z-점수: ddof를 같게 맞추면 평균 0·표준편차 1
for d in (0, 1):
    z = (x - x.mean()) / x.std(ddof=d)
    assert np.isclose(z.mean(), 0) and np.isclose(z.std(ddof=d), 1)
z0 = (x - x.mean()) / x.std()
assert not np.isclose(z0.std(ddof=1), 1) and np.allclose(z0, (2 * x + 3 - (2 * x + 3).mean()) / (2 * x + 3).std())
const, nwarn = warned(lambda: (np.full(3, 5.0) - 5.0) / np.full(3, 5.0).std())  # 표준편차 0: 0/0
assert np.isnan(const).all() and nwarn >= 1
print("quiz ok")
