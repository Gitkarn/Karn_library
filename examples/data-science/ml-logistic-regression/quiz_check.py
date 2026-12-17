# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 데이터·학습률·시작점에서 확인한 관측이고 일반 정리로 쓰지 않는다. 경계 반례(|z|가 아주 크거나 작을 때, 레이블이 한 종류일 때,
# w = 0일 때, 선형 분리 가능일 때)를 함께 확인한다. 부동소수 값은 허용 오차로 비교하고(rtol=0과 atol로 절대 차이만 쓴다) 출력에는 True와 반올림한 값만 찍는다.
import warnings

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression

hours = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.2, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0])
passed = np.array([0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1])
train = np.array([0, 2, 3, 4, 6, 8, 9, 10, 11])
x, y = hours[train], passed[train]

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def log_loss(y, z):
    return float((y * np.logaddexp(0, -z) + (1 - y) * np.logaddexp(0, z)).mean())

def grad(x, y, t):  # 본문의 기울기 Aᵀ(p - y)/n (y가 0과 1일 때의 식)
    A = np.column_stack([x, np.ones(len(x))])
    return A.T @ (sigmoid(A @ t) - y) / len(y)

def descend(x, y, lr, steps):
    t = np.zeros(2)
    for _ in range(steps):
        t = t - lr * grad(x, y, t)
    return t

# 예측 문제와 16강 복습(Q1)
assert sigmoid(0.0) == 0.5
assert np.allclose(descend(np.array([1.0, 3.0]), np.array([0, 1]), 1.0, 1), [0.5, 0.0], rtol=0, atol=1e-12)

# 시그모이드: 수학적으로 (0, 1), 단조증가, σ(0) = 0.5, σ(-z) = 1 - σ(z). 부동소수에서는 경계가 다르다
z = np.linspace(-10, 10, 2001)
p = sigmoid(z)
assert (p > 0).all() and (p < 1).all() and (np.diff(p) > 0).all()
assert np.allclose(sigmoid(-z), 1 - sigmoid(z), rtol=0, atol=1e-12)
assert sigmoid(40.0) == 1.0 and sigmoid(41.0) == sigmoid(40.0)  # |z|가 크면 1.0으로 반올림되어 증가가 멈춘 것처럼 보인다
assert 0.0 < sigmoid(-40.0) < 1e-17
with warnings.catch_warnings():
    warnings.simplefilter("error")
    try:
        sigmoid(-800.0)
        raise AssertionError("exp 넘침 경고가 나야 한다")
    except RuntimeWarning:
        pass
    assert log_loss(np.array([1]), np.array([-800.0])) == 800.0  # z에서 바로 계산하면 경고 없이 정의된다
    assert log_loss(np.array([1]), np.array([800.0])) == 0.0
    assert log_loss(np.array([0]), np.array([800.0])) == 800.0

# 임계값 0.5 판정: 수학적으로 z >= 0과 같지만 |z|가 아주 작으면 p가 0.5로 반올림되어 다르다. 그래서 z로 판정한다
assert sigmoid(-1e-17) == 0.5 and sigmoid(-1e-17) >= 0.5 and not (-1e-17 >= 0)
# 동점(z = 0)은 약속이다: 본문은 1, scikit-learn의 predict는 0
tie = LogisticRegression().fit(np.array([[1.0], [2.0], [3.0], [4.0]]), np.array([0, 0, 1, 1]))
tie.coef_, tie.intercept_ = np.array([[1.0]]), np.array([-2.0])
assert tie.decision_function([[2.0]])[0] == 0.0 and tie.predict([[2.0]])[0] == 0 and tie.predict([[2.001]])[0] == 1

# 결정 경계: 한 특성이면 x = -b/w(w ≠ 0), w = 0이면 경계가 없고 b의 부호가 전체를 정한다
assert -(-6.0) / 2.0 == 3.0  # w = 2, b = -6이면 x = 3
for b in (1.0, -1.0):
    assert len({bool(0.0 * v + b >= 0) for v in hours}) == 1
# 특성 둘: w = (1, 2), b = -4이면 직선 x1 + 2·x2 = 4
w2, b2 = np.array([1.0, 2.0]), -4.0
pts = np.array([[1.0, 1.0], [2.0, 1.0], [3.0, 2.0], [4.0, 0.0], [0.0, 2.0]])
zz = pts @ w2 + b2
assert zz.tolist() == [-1.0, 0.0, 3.0, 0.0, 0.0] and (zz >= 0).astype(int).tolist() == [0, 1, 1, 1, 1]
assert round(float(sigmoid(-1.0)), 3) == 0.269 and round(float(sigmoid(3.0)), 3) == 0.953

# 교차 엔트로피: y = 1에서 -ln p. 0.9, 0.5, 0.1이면 0.105, 0.693, 2.303
assert [round(float(-np.log(q)), 3) for q in (0.9, 0.5, 0.1)] == [0.105, 0.693, 2.303]
# 모든 확률이 0.5이면 레이블이 어떻든(한 종류뿐이어도) 손실은 ln 2
for lab in (np.array([0, 1, 1]), np.array([1, 1, 1]), np.array([0, 0, 0])):
    assert abs(log_loss(lab, np.zeros(3)) - np.log(2)) < 1e-12
# 손실은 0 이상이고 확신하며 틀릴수록 크다(p = 0.01로 y = 1을 맞히면 4.605)
assert log_loss(np.array([1]), np.array([np.log(0.01 / 0.99)])) > log_loss(np.array([1]), np.array([0.0]))
# p가 정확히 0이나 1이면 log(0)이다. 그대로 쓰면 경고와 inf, 본문은 z에서 계산한다
with warnings.catch_warnings():
    warnings.simplefilter("error")
    try:
        float(-np.log(1.0 - sigmoid(40.0)))
        raise AssertionError("log(0) 경고가 나야 한다")
    except RuntimeWarning:
        pass

# 기울기 Aᵀ(p - y)/n은 중심차분(15강)과 절대 차이 1e-6 안에서 같다(y는 0과 1)
def loss_t(t):
    return log_loss(y, t[0] * x + t[1])

for t0 in (np.zeros(2), np.array([0.5, -1.0]), np.array([-1.0, 2.0])):
    num = np.array([(loss_t(t0 + h) - loss_t(t0 - h)) / 2e-6 for h in (np.array([1e-6, 0.0]), np.array([0.0, 1e-6]))])
    assert np.allclose(num, grad(x, y, t0), rtol=0, atol=1e-6)

# 이 데이터(선형 분리 불가능)에서 학습률 0.1: 처음 200단계 손실이 줄고, 20000단계 뒤 기울기가 0에 가깝다
t = np.zeros(2)
prev = loss_t(t)
for _ in range(200):
    t = t - 0.1 * grad(x, y, t)
    assert loss_t(t) <= prev
    prev = loss_t(t)
w, b = descend(x, y, 0.1, 20000)
assert np.abs(grad(x, y, np.array([w, b]))).max() < 1e-9
assert set(y.tolist()) == {0, 1}  # 훈련 레이블에 두 종류가 모두 있다

assert sklearn.__version__.startswith("1.10.")  # 본문의 alpha·C 설명은 이 버전의 API다. 핀을 올리면 본문부터 다시 확인한다
# scikit-learn 1.10: alpha=0이 규제 없음, 기본은 alpha=1.0이고 C는 지원 중단(쓰면 FutureWarning)
m0 = LogisticRegression(alpha=0.0, max_iter=1000).fit(x[:, None], y)
m1 = LogisticRegression().fit(x[:, None], y)
assert m1.get_params()["alpha"] == 1.0 and m1.get_params()["C"] == "deprecated"
with warnings.catch_warnings(record=True) as rec:
    warnings.simplefilter("always")
    LogisticRegression(C=10.0).fit(x[:, None], y)
assert [r.category.__name__ for r in rec] == ["FutureWarning"]
assert np.allclose([m0.coef_[0, 0], m0.intercept_[0]], [w, b], rtol=0, atol=1e-3)
assert np.sign(m1.coef_[0, 0]) == np.sign(w) and abs(m1.coef_[0, 0]) < abs(w)
# 두 모델의 계수가 다른 이유: m1은 규제 항이 더해진 다른 목적함수(평균 손실 + alpha/(2n)·w²)의 최솟값이다(절편은 규제하지 않음)
t1 = np.array([m1.coef_[0, 0], m1.intercept_[0]])
g1 = grad(x, y, t1) + np.array([1.0 * t1[0] / len(y), 0.0])
assert np.abs(g1).max() < 1e-3 and np.abs(grad(x, y, t1)).max() > 1e-2
# 예측 클래스: 모든 점의 |z|가 0.2 이상이라 동점이나 반올림에 걸리지 않고 세 모델이 같다
for m in (m0, m1):
    zs = m.decision_function(hours[:, None])
    assert np.abs(zs).min() > 0.2
    assert (m.predict(hours[:, None]) == (zs >= 0)).all()
assert (m0.predict(hours[:, None]) == m1.predict(hours[:, None])).all() and (m0.predict(hours[:, None]) == (w * hours + b >= 0)).all()
proba = m0.predict_proba(hours[:, None])  # 열 순서는 classes_ = [0, 1]이라 둘째 열이 클래스 1의 확률
assert m0.classes_.tolist() == [0, 1] and np.allclose(proba[:, 1], sigmoid(m0.decision_function(hours[:, None])), rtol=0, atol=1e-9)
# 입력 조건: X는 2차원, 레이블은 두 종류 이상
for bad in (lambda: LogisticRegression().fit(x, y), lambda: LogisticRegression().fit(x[:, None], np.zeros(len(x), dtype=int))):
    try:
        bad()
        raise AssertionError("ValueError가 나야 한다")
    except ValueError:
        pass

# 선형 분리 가능 + 규제 없음: 손실은 줄지만 (w, b)의 크기가 단계가 늘수록 커진다. 기울기도 0이 되지 않는다
xs, ys = np.array([1.0, 2.0, 3.0, 4.0]), np.array([0, 0, 1, 1])
norms = [float(np.linalg.norm(descend(xs, ys, 0.5, n))) for n in (1000, 5000, 20000)]
assert norms[0] < norms[1] < norms[2]
losses = [log_loss(ys, descend(xs, ys, 0.5, n)[0] * xs + descend(xs, ys, 0.5, n)[1]) for n in (1000, 20000)]
assert 0 < losses[1] < losses[0]
assert np.abs(grad(xs, ys, descend(xs, ys, 0.5, 20000))).max() > 1e-4
# 같은 x에서 레이블을 한 칸 바꿔 분리 불가능하게 하면 크기가 멈춘다(기울기가 0에 가깝다)
for ys2 in (np.array([0, 1, 0, 1]), np.array([0, 0, 1, 0])):
    assert np.abs(grad(xs, ys2, descend(xs, ys2, 0.5, 5000))).max() < 1e-9
# 분리 가능이어도 규제가 있으면(기본 alpha=1.0) 계수가 유한하고 예측 클래스가 모두 맞는다
ms = LogisticRegression().fit(xs[:, None], ys)
assert np.isfinite(ms.coef_).all() and (ms.predict(xs[:, None]) == ys).all()

print("σ(0)", sigmoid(0.0), "σ(-1)", round(float(sigmoid(-1.0)), 3))
print("교차 엔트로피(y=1) p=0.9, 0.5, 0.1:", [round(float(-np.log(q)), 3) for q in (0.9, 0.5, 0.1)])
print("한 단계 뒤", np.round(descend(np.array([1.0, 3.0]), np.array([0, 1]), 1.0, 1), 2).tolist())
print("부동소수 경계: σ(40) == 1.0", sigmoid(40.0) == 1.0, "z = -1e-17에서 p >= 0.5", bool(sigmoid(-1e-17) >= 0.5), "z >= 0", bool(-1e-17 >= 0))
print("분리 가능일 때 크기가 늘어난다", norms[0] < norms[1] < norms[2])
