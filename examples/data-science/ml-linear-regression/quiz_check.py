# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 데이터·분리·학습률에서만 확인한 것이고 일반 정리로 쓰지 않는다. 부동소수 값은 허용 오차로 비교하고(np.allclose는 rtol=0과 atol로 절대 차이만 쓴다)
# 기대 출력에는 허용 오차 검사 결과와 반올림한 값만 찍는다. 난수는 default_rng 시드를 쓰되 값 자체가 아니라 불변식만 확인한다.
import numpy as np
from sklearn.linear_model import LinearRegression

area = np.array([30.0, 35.0, 42.0, 50.0, 55.0, 63.0, 70.0, 78.0, 85.0, 95.0, 40.0, 60.0])
age = np.array([20.0, 8.0, 15.0, 5.0, 12.0, 3.0, 18.0, 10.0, 6.0, 2.0, 25.0, 9.0])
tag = np.array([0.0, 3.0, 0.0, 0.0, 2.0, 1.0, 0.0, 1.0, 1.0, 2.0, 0.0, 1.0])
price = np.array([1.2, 1.9, 1.7, 2.7, 2.6, 3.4, 2.9, 3.6, 4.3, 4.9, 1.5, 3.2])
test = np.array([1, 4, 7, 10])
train = np.array([i for i in range(12) if i not in test])

def design(x):
    return np.column_stack([x, np.ones(len(x))])

def r2(y, p):
    return 1 - float(((y - p) ** 2).sum()) / float(((y - y.mean()) ** 2).sum())

def fit(cols, idx, **kw):
    X = np.column_stack(cols)
    return LinearRegression(**kw).fit(X[idx], price[idx]), X

# 예측 문제: 한 직선 위의 세 점이면 w = 2, b = 0
x3 = np.array([1.0, 2.0, 3.0])
w3 = np.linalg.lstsq(design(x3), 2 * x3, rcond=None)[0]
assert np.allclose(w3, [2.0, 0.0], rtol=0, atol=1e-12)

# 이론 1: 이 데이터에서 열 독립(랭크 = 열 수)을 확인한다. x가 모두 같으면 열이 종속이고, 이 경우 서로 다른 해가 같은 MSE를 준다
assert np.linalg.matrix_rank(design(area[train])) == 2
same = design(np.full(5, 4.0))
assert np.linalg.matrix_rank(same) == 1
ys = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
for t in ([0.75, 0.0], [0.0, 3.0], [0.5, 1.0]):  # w·4 + b = 3인 서로 다른 (w, b)는 같은 예측과 같은 MSE
    assert np.allclose(same @ np.array(t), 3.0, rtol=0, atol=1e-12) and abs(((same @ np.array(t) - ys) ** 2).mean() - 2.0) < 1e-12

# 이론 2: 정규방정식·lstsq·sklearn은 이 데이터(조건이 양호)에서 절대 차이 1e-8 안에서 같다
A, y = design(area[train]), price[train]
ne = np.linalg.solve(A.T @ A, A.T @ y)
ls, _, rank, _ = np.linalg.lstsq(A, y, rcond=None)
model = LinearRegression().fit(area[train, None], y)
assert rank == 2 and np.allclose(ne, ls, rtol=0, atol=1e-8) and np.allclose([*model.coef_, model.intercept_], ls, rtol=0, atol=1e-8)
# MSE의 기울기는 해에서 0이다(정규방정식은 이 조건이다)
assert np.abs(2 * A.T @ (A @ ls - y) / len(y)).max() < 1e-9

# 열이 종속이거나 표본이 열보다 적으면 AᵀA의 랭크가 모자란다. solve가 어떻게 실패하는지는 환경에 따라 다를 수 있어 단언하지 않는다
dup = np.column_stack([area[train], 2 * area[train], np.ones(len(train))])
assert np.linalg.matrix_rank(dup.T @ dup) == 2 < 3
res = np.linalg.lstsq(dup, y, rcond=None)
assert res[2] == 2 and np.allclose(dup @ res[0], A @ ls, rtol=0, atol=1e-8)  # lstsq는 랭크 2를 알려 주고 예측은 1특성 모델과 허용 오차 안에서 같다
assert np.linalg.matrix_rank(np.column_stack([area[:2], age[:2], np.ones(2)])) == 2 < 3  # 표본 2개, 열 3개
try:
    np.linalg.solve(dup.T @ dup, dup.T @ y)
except np.linalg.LinAlgError:
    pass  # 이 환경에서는 오류가 나지만 오류 대신 값이 나오는 환경도 있을 수 있다

# 열이 독립(랭크 2)이어도 조건수가 크면 float 계산은 방법마다 오차가 달라진다: x = 1 + 1e-7·arange(8), y = 3x + 1
# 정규방정식의 오차 크기는 플랫폼·행 순서에 따라 1e-2에서 1e-16까지 달라지므로(실제로 행 순서 [0,1,5,6,2,4,7,3]에서 약 4e-16) 하한이든 값이든 단언하지 않는다
# 대신 같은 수학 문제임(정확한 유리수 풀이와 lstsq가 일치)과 조건수가 크다는 것만 큰 여유로 확인한다
from fractions import Fraction as Fr
def exact_normal(B, yv):  # float 입력을 정확히 유리수로 보고 2×2 정규방정식을 푼다
    r = [[Fr(float(v)) for v in row] for row in B]
    yy = [Fr(float(v)) for v in yv]
    a11, a12, a22 = (sum(q[i] * q[j] for q in r) for i, j in ((0, 0), (0, 1), (1, 1)))
    b1, b2 = (sum(q[i] * v for q, v in zip(r, yy)) for i in (0, 1))
    d = a11 * a22 - a12 * a12
    return [float((a22 * b1 - a12 * b2) / d), float((a11 * b2 - a12 * b1) / d)]
xc = 1 + 1e-7 * np.arange(8)
yc_ = 3 * xc + 1
for order in ([0, 1, 2, 3, 4, 5, 6, 7], [0, 1, 5, 6, 2, 4, 7, 3], [7, 6, 5, 4, 3, 2, 1, 0], [3, 0, 6, 1, 7, 2, 5, 4]):
    Ac, yo = design(xc[order]), yc_[order]
    assert np.linalg.matrix_rank(Ac) == 2
    assert np.linalg.cond(Ac) > 1e6 and np.linalg.cond(Ac.T @ Ac) > 1e12  # 관측값은 각각 약 8.7e6, 7.6e13
    ls_c = np.linalg.lstsq(Ac, yo, rcond=None)[0]
    assert np.allclose(ls_c, [3, 1], rtol=0, atol=1e-6)
    assert np.allclose(exact_normal(Ac, yo), ls_c, rtol=0, atol=1e-6)  # 정규방정식의 정확한 해와 lstsq가 같은 문제를 푼다
# np.allclose의 기본 rtol 때문에 atol만 쓰면 절대 기준이 아니다
assert np.allclose([1.000001], [1.0], atol=1e-9) and not np.allclose([1.000001], [1.0], rtol=0, atol=1e-9)

# lstsq는 아주 작은 특이값을 버린 수치 문제의 최소 노름 해를 준다: 원래 문제의 최소제곱 해가 아닐 수 있다
At, yt = np.array([[1.0, 0, 0], [0, 1e-17, 0]]), np.array([0.0, 1.0])
sol, _, rk, _ = np.linalg.lstsq(At, yt, rcond=None)
assert rk == 1 and np.allclose(sol, 0, rtol=0, atol=1e-12) and abs(np.linalg.norm(At @ sol - yt) - 1) < 1e-12  # 수치 랭크 1, 잔차 노름 1
assert np.linalg.norm(At @ np.array([0.0, 1e17, 0.0]) - yt) < 1e-12  # 정확한 최소제곱 해는 잔차 0
# x가 거의 상수이면 [x, 2x, 1]의 lstsq 수치 랭크는 수학적 랭크(2)와 다르다
xn = np.array([1.0, 1 + 1e-15, 1.0, 1.0])
assert np.linalg.lstsq(np.column_stack([xn, 2 * xn, np.ones(4)]), xn, rcond=None)[2] == 1

# 경사하강법: 표준화 전 lr 0.1은 발산, 표준화 뒤는 수렴. 표준화한 이 예에서는 0 < lr < 1에서 수렴하고 lr > 1에서 발산한다
def descend(Am, yv, lr, steps):
    t = np.zeros(Am.shape[1])
    for _ in range(steps):
        t = t - lr * 2 * Am.T @ (Am @ t - yv) / len(yv)
        if np.abs(t).max() > 1e12:
            return None
    return t

m_, s_ = area[train].mean(), area[train].std()
Az = design((area[train] - m_) / s_)
assert descend(A, y, 0.1, 100) is None
for lr, ok in ((0.1, True), (0.5, True), (0.9, True), (1.1, False), (1.5, False)):
    t = descend(Az, y, lr, 3000)
    assert (t is not None) == ok, lr
    if ok:
        assert np.allclose([t[0] / s_, t[1] - t[0] * m_ / s_], ls, rtol=0, atol=1e-6), lr
assert np.allclose(np.linalg.eigvalsh(2 * Az.T @ Az / len(y)), [2.0, 2.0], rtol=0, atol=1e-9)  # 표준화한 열의 헤세 행렬 고윳값이 2라서 수렴 조건이 0 < lr < 1
assert np.linalg.eigvalsh(2 * A.T @ A / len(y)).max() > 1e3  # 표준화 전은 큰 고윳값 때문에 lr 0.1이 훨씬 너무 크다

# 표준화(절편 포함, 열 독립)가 예측을 바꾸지 않는 것은 정확한 최소제곱의 성질이다. 조건이 양호한 이 면적 예에서는 절대 차이 1e-9 안에서 같았다(아래 1e17 열은 반례): 훈련 평균·표준편차로 훈련·테스트를 모두 변환
mz = LinearRegression().fit(((area[train] - m_) / s_)[:, None], y)
assert np.allclose(mz.predict(((area[test] - m_) / s_)[:, None]), model.predict(area[test, None]), rtol=0, atol=1e-9)

# 열(특성) 크기: 본문은 x = [0,1,2], y = [1,3,5]의 관측만 쓴다: 열이 독립인 정확한 최소제곱 (w, b)는 (2, 1)이고 2x이면 (1, 1), 예측은 같다
xs, ys3 = np.array([0.0, 1.0, 2.0]), np.array([1.0, 3.0, 5.0])
for k, wb in ((1, [2.0, 1.0]), (2, [1.0, 1.0])):
    th = np.linalg.lstsq(design(k * xs), ys3, rcond=None)[0]
    sk = LinearRegression().fit((k * xs)[:, None], ys3)
    assert np.allclose(th, wb, rtol=0, atol=1e-9) and np.allclose([*sk.coef_, sk.intercept_], wb, rtol=0, atol=1e-9)
    assert np.allclose(design(k * xs) @ th, ys3, rtol=0, atol=1e-9)
# 일반 규칙은 조건이 모두 있어야 한다: 설계 행렬의 열이 독립이고, 정확한 최소제곱이며, 0이 아닌 배율 k를 곱한 그 열의 계수만 1/k배가 되고 다른 계수와 절편, 예측은 같다
xi = np.arange(5.0)
yi = 2 * xi - 3 * xi ** 2 + 4 + np.array([0.5, -0.3, 0.2, -0.4, 0.1])
base_th = np.linalg.lstsq(np.column_stack([xi, xi ** 2, np.ones(5)]), yi, rcond=None)[0]
for k in (2.0, -2.0, 0.5):
    Ak = np.column_stack([k * xi, xi ** 2, np.ones(5)])
    assert np.linalg.matrix_rank(Ak) == 3
    thk = np.linalg.lstsq(Ak, yi, rcond=None)[0]
    assert np.allclose(thk, [base_th[0] / k, base_th[1], base_th[2]], rtol=0, atol=1e-9)
    assert np.allclose(Ak @ thk, np.column_stack([xi, xi ** 2, np.ones(5)]) @ base_th, rtol=0, atol=1e-9)
# 반례: 열이 종속(중복 열 [x, x])이면 최소 노름 해가 (1, 1)이고 첫 열만 2배한 [2x, x]는 (0.8, 0.4)로 첫 계수가 절반이 아니고 다른 계수도 달라진다(절편 1, 예측은 같다)
yd = 2 * xs + 1
for first, wd in ((1.0, [1.0, 1.0, 1.0]), (2.0, [0.8, 0.4, 1.0])):
    Ad = np.column_stack([first * xs, xs, np.ones(3)])
    assert np.linalg.matrix_rank(Ad) == 2
    thd = np.linalg.lstsq(Ad, yd, rcond=None)[0]
    assert np.allclose(thd, wd, rtol=0, atol=1e-9) and np.allclose(Ad @ thd, yd, rtol=0, atol=1e-9)
# 0배는 열을 없애는 효과라 배율 규칙에서 제외한다: [0·x, x]의 랭크는 [x]와 같은 2(절편 포함)이고 첫 계수는 0
Az0 = np.column_stack([0 * xs, xs, np.ones(3)])
assert np.linalg.matrix_rank(Az0) == 2 and abs(np.linalg.lstsq(Az0, yd, rcond=None)[0][0]) < 1e-9

# 이론 3: score는 R², 평가하는 세트 자신의 평균 기준
pt = model.predict(area[test, None])
assert abs(model.score(area[test, None], price[test]) - r2(price[test], pt)) < 1e-12
assert round(model.score(area[train, None], y), 3) == 0.936 and round(r2(price[test], pt), 3) == 0.867
assert round(float(((price[test] - pt) ** 2).mean()), 3) == 0.084
# 평균 예측기의 R²: -(테스트 평균 - 훈련 평균)² / 테스트 분산 (0이 아니다), 같은 평균이면 0
c = y.mean()
assert abs(r2(price[test], np.full(4, c)) + (price[test].mean() - c) ** 2 / price[test].var()) < 1e-12
assert round(r2(price[test], np.full(4, c)), 2) == -0.64 and r2(price[test], np.full(4, price[test].mean())) == 0.0
assert abs(r2(y, np.full(len(y), c))) < 1e-12  # 자기 훈련 세트에서는 0
# 테스트 R²가 음수일 수 있다(위), 절편이 없는 모델은 훈련 R²도 음수일 수 있다(레이블이 평균에서 멀 때)
shift = LinearRegression(fit_intercept=False).fit(area[train, None], y - 100.0)
assert shift.score(area[train, None], y - 100.0) < 0

# 절편이 있으면 훈련 잔차 합의 절댓값이 1e-9 미만, 없으면 이 예에서는 0이 아니다
assert abs((y - model.predict(area[train, None])).sum()) < 1e-9
noint = LinearRegression(fit_intercept=False).fit(area[train, None], y)
assert abs((y - noint.predict(area[train, None])).sum()) > 0.1

# R²: y가 상수이면 식의 분모가 0이라 sklearn은 완전 예측 1.0, 아니면 0.0, 평가 표본이 1개이면 경고와 NaN을 돌려준다
import warnings
xk = np.array([[-1.0], [-1.0], [1.0], [1.0]])
mc = LinearRegression().fit(xk, np.full(4, 5.0))
from sklearn.metrics import r2_score  # score는 r2_score를 부른다. 예측값을 직접 줘서 부동소수 예측 오차 없이 분기만 본다
assert r2_score(np.full(4, 5.0), np.full(4, 5.0)) == 1.0 and r2_score(np.full(4, 5.0), np.full(4, 4.0)) == 0.0
# 그래서 점수 0이 "평균 예측과 오차 제곱합이 같다"는 뜻인 것은 y가 상수가 아닐 때뿐이다: y = 5를 6으로 예측하면 점수 0.0이지만 오차 제곱합 4, 평균 예측은 0
assert r2_score(np.full(4, 5.0), np.full(4, 6.0)) == 0.0 and ((np.full(4, 5.0) - 6.0) ** 2).sum() == 4.0
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    assert np.isnan(mc.score(xk[:1], np.full(1, 5.0))) and len(caught) == 1
# 열을 더해도 훈련 R²가 줄지 않는다는 명제는 정확한 최소제곱의 것이다: 목표 x에 x만 쓰면 1.0, x 자신의 1e17배 열을 더해도 1.0, x와 직교하는 1e17·[-1,1,-1,1]을 더하면 수치 랭크 절단으로 0.0, 그 열을 [-1,1,-1,1]로 쓰면 1.0
tk = np.array([-1.0, -1.0, 1.0, 1.0])
same_dir = np.column_stack([tk, 1e17 * tk])
assert abs(LinearRegression().fit(same_dir, tk).score(same_dir, tk) - 1.0) < 1e-12
big = np.column_stack([tk, 1e17 * np.array([-1.0, 1.0, -1.0, 1.0])])
unit = np.column_stack([tk, np.array([-1.0, 1.0, -1.0, 1.0])])
assert abs(LinearRegression().fit(tk[:, None], tk).score(tk[:, None], tk) - 1.0) < 1e-12
assert abs(LinearRegression().fit(big, tk).score(big, tk)) < 1e-6 and abs(LinearRegression().fit(unit, tk).score(unit, tk) - 1.0) < 1e-12
# 표준화가 예측을 바꾼 예: [tk, 1e17·z]를 훈련 평균·표준편차로 표준화하면 sklearn의 수치 랭크 1 → 2, 훈련 점수 0 → 1, 예측 최대 차이 1
from sklearn.preprocessing import StandardScaler
before = LinearRegression().fit(big, tk)
Zs = StandardScaler().fit_transform(big)
after = LinearRegression().fit(Zs, tk)
assert before.rank_ == 1 and after.rank_ == 2
assert abs(before.score(big, tk)) < 1e-6 and abs(after.score(Zs, tk) - 1.0) < 1e-12
assert abs(np.abs(before.predict(big) - after.predict(Zs)).max() - 1.0) < 1e-6
# 훈련 R²의 0~1 범위·단조성은 R²가 정의되는 비상수 훈련 레이블에서의 명제다: 표본 1개의 상수 레이블은 절편 있는 정확한 최소제곱으로 완전 예측, 잔차 합 0이지만 score는 경고와 NaN
one = LinearRegression().fit([[0.0]], [5.0])
assert abs(one.predict([[0.0]])[0] - 5.0) < 1e-9
with warnings.catch_warnings(record=True) as caught1:
    warnings.simplefilter("always")
    assert np.isnan(one.score([[0.0]], [5.0])) and len(caught1) == 1
# Q3: 열 [x, 2x, 1]의 랭크는 x가 비상수이면 2, 상수이면 1이다(위 dup는 비상수)
assert np.linalg.matrix_rank(np.column_stack([np.ones(4), 2 * np.ones(4), np.ones(4)])) == 1

# 이 데이터에서 특성을 더하면 훈련 R²가 줄지 않았다(절편 포함, 연식·번호 열과 난수 열 200개), 테스트 R²는 이 예에서 줄었다
base, X1 = fit((area,), train)
tr1, te1 = base.score(X1[train], y), base.score(X1[test], price[test])
for extra in (age, tag):
    mm, X2 = fit((area, extra), train)
    assert mm.score(X2[train], y) >= tr1 - 1e-12
rng = np.random.default_rng(0)
for _ in range(200):
    mm, X2 = fit((area, rng.normal(size=12)), train)
    assert mm.score(X2[train], y) >= tr1 - 1e-12 and 0 <= mm.score(X2[train], y) <= 1
mt, Xt = fit((area, tag), train)
assert round(mt.score(Xt[train], y), 3) == 0.963 and round(mt.score(Xt[test], price[test]), 3) == 0.304 and mt.score(Xt[test], price[test]) < te1
ma, Xa = fit((area, age), train)
assert round(ma.score(Xa[train], y), 3) == 0.991 and round(ma.score(Xa[test], price[test]), 3) == 0.971 and np.allclose(ma.coef_, [0.044, -0.052], rtol=0, atol=5e-4)

# 이상치 한 점이 직선을 크게 바꾼다(이 예: 훈련 가격 하나를 1.7에서 9.0으로)
y_out = y.copy()
y_out[2] = 9.0
out = LinearRegression().fit(area[train, None], y_out)
assert abs(out.coef_[0] - model.coef_[0]) > 0.5 * abs(model.coef_[0]) or abs(out.intercept_ - model.intercept_) > 1.0
# 외삽: 훈련 범위(30~95) 밖의 면적에 직선을 쓰면 값은 나오지만 맞는지는 데이터가 말해 주지 않는다. 곡선 y = x²를 직선으로 맞추면
xq = np.arange(0.0, 11.0)
sq = LinearRegression().fit(xq[:, None], xq ** 2)
assert 0.9 < sq.score(xq[:, None], xq ** 2) < 1  # 곡선이어도 R²가 높다
resid = xq ** 2 - sq.predict(xq[:, None])
assert resid[0] > 0 and resid[-1] > 0 and resid[5] < 0  # 잔차의 부호가 규칙적이다(직선이 맞지 않는다)
assert abs(sq.predict(np.array([[30.0]]))[0] - 900.0) > 300  # 훈련 범위 밖 30에서는 크게 어긋난다

# 분리와 시드에 따라 테스트 점수가 흔들린다: 같은 데이터를 시드 0~19로 8/4 분리해 점수가 한 가지가 아니다
scores = set()
for seed in range(20):
    p = np.random.default_rng(seed).permutation(12)
    mm = LinearRegression().fit(area[p[:8], None], price[p[:8]])
    scores.add(round(mm.score(area[p[8:], None], price[p[8:]]), 3))
assert len(scores) > 10

# 상관은 인과가 아니다: 수식으로 확인할 일은 아니고 본문에서 서술만 한다
# Q2: 1차원 X는 ValueError
try:
    LinearRegression().fit(area[train], y)
    raise AssertionError("ValueError가 나야 한다")
except ValueError as e:
    print(type(e).__name__)
print("quiz ok")
