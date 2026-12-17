# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 데이터·시드·설정에서 확인한 관측이고 일반 정리로 쓰지 않는다. 경계 반례(깊이 0, 한 클래스뿐인 노드, 모든 특성이 같은 값,
# 특성 값이 같은데 레이블이 다른 행, 첫 분할의 이득이 0인 XOR, 포레스트가 단일 트리보다 못한 시드, 잡음 특성의 중요도)를 함께 확인한다.
# 난수는 default_rng 시드로 만들고, 트리와 포레스트에는 random_state를, 포레스트에는 n_jobs=1을 준다. 부동소수 값은 rtol=0과 atol로 절대 차이만 쓴다.
import warnings

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

def gini(y):
    p = np.bincount(y, minlength=2) / len(y)
    return 1 - float((p ** 2).sum())

def best_gain(X, y, j):  # 특성 j의 가능한 모든 임계값 중 정보 이득의 최댓값
    out = 0.0
    for t in np.unique(X[:, j])[:-1]:
        m = X[:, j] <= t
        out = max(out, gini(y) - (m.sum() * gini(y[m]) + (~m).sum() * gini(y[~m])) / len(y))
    return out

def noisy(seed, n, p=2):
    r = np.random.default_rng(seed)
    X = r.uniform(-1, 1, (n, p))
    return X, ((X[:, 0] > 0) ^ (r.random(n) < 0.2)).astype(int)

def xor(seed, n):
    r = np.random.default_rng(seed)
    c = r.integers(0, 2, (n, 2))
    return np.where(c == 1, 1.0, -1.0) + 0.3 * r.standard_normal((n, 2)), (c[:, 0] != c[:, 1]).astype(int)

def close(a, b, atol=1e-9):
    return bool(np.allclose(a, b, rtol=0, atol=atol))

def forest(seed=0, **k):
    return RandomForestClassifier(n_estimators=25, random_state=seed, n_jobs=1, **k)

# 22강 복습(Q1): TP 4, FP 1, FN 4, TN 11이면 재현율 4/8
assert 4 / (4 + 4) == 0.5
# Q2: 레이블 [0, 1, 1, 1]의 지니는 1 - (0.25^2 + 0.75^2) = 0.375, 한 클래스뿐이면 0, 5:5이면 0.5
assert abs(gini(np.array([0, 1, 1, 1])) - 0.375) < 1e-12 and gini(np.array([1, 1, 1])) == 0.0 and gini(np.array([0, 1] * 5)) == 0.5
# 손계산: 8행에서 질문 x <= 3.5의 정보 이득은 0.5 - (3 * 0 + 5 * 0.32) / 8 = 0.3. 다른 임계값의 이득은 모두 이보다 작아 최댓값이 하나다
x = np.arange(1, 9, dtype=float).reshape(-1, 1)
y = np.array([0, 0, 0, 1, 1, 1, 0, 1])
g = {i + 0.5: gini(y) - (i * gini(y[:i]) + (8 - i) * gini(y[i:])) / 8 for i in range(1, 8)}
assert abs(g[3.5] - 0.3) < 1e-12 and abs(gini(y[3:]) - 0.32) < 1e-12
assert sorted(g.values())[-1] - sorted(g.values())[-2] > 0.1
stump = DecisionTreeClassifier(max_depth=1, random_state=0).fit(x, y)  # 기본 criterion은 gini
assert DecisionTreeClassifier().criterion == "gini" and stump.tree_.threshold[0] == 3.5
assert np.allclose(stump.tree_.impurity[:3], [0.5, 0.0, 0.32], rtol=0, atol=1e-12) and stump.get_depth() == 1

# 경계: max_depth는 1 이상이거나 None이고 0은 오류다. 한 클래스뿐인 노드는 더 나누지 않는다(깊이 0, 잎 1개).
# 모든 특성이 같은 값이면 나눌 질문이 없어 섞인 레이블이어도 깊이 0이고 다수 클래스를 예측한다
try:
    DecisionTreeClassifier(max_depth=0).fit(x, y)
    raise AssertionError("max_depth=0이 받아들여짐")
except ValueError:
    pass
pure = DecisionTreeClassifier(random_state=0).fit(x, np.ones(8, dtype=int))
assert pure.get_depth() == 0 and pure.get_n_leaves() == 1 and pure.predict([[100.0]]).tolist() == [1]
const = DecisionTreeClassifier(random_state=0).fit(np.ones((5, 2)), [0, 1, 1, 1, 0])
assert const.get_depth() == 0 and const.predict([[1.0, 1.0]]).tolist() == [1]

# 깊이와 정확도(시드 0의 고정 예): 훈련 정확도는 깊이를 늘리면서 줄지 않았고, 깊이 1에서는 검증 정확도가 훈련보다 높았다. 특성 값이 연속이어도 서로 다른 후보 질문의 분할 이득은 같을 수 있다(동점):
# 이 데이터에 제한 없는 트리를 맞춘 노드 16(행 [9, 37, 52, 60])에서 특성 0과 특성 1의 최대 지니 이득이 모두 0.375다
Xt, yt = noisy(0, 80)
Xv, yv = noisy(1000, 400)
tr, va = [], []
for d in (1, 2, 3, 5, None):
    m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(Xt, yt)
    tr.append(round(m.score(Xt, yt), 3))
    va.append(round(m.score(Xv, yv), 3))
assert tr == [0.775, 0.812, 0.85, 0.912, 1.0] and va == [0.792, 0.775, 0.733, 0.725, 0.657] and va[0] > tr[0]
full_ = DecisionTreeClassifier(random_state=0).fit(Xt, yt)
n16 = np.where(full_.decision_path(Xt).toarray()[:, 16])[0]
assert full_.tree_.n_node_samples[16] == 4 and n16.tolist() == [9, 37, 52, 60] and full_.tree_.feature[16] == 1
assert abs(best_gain(Xt[n16], yt[n16], 0) - 0.375) < 1e-12 and abs(best_gain(Xt[n16], yt[n16], 1) - 0.375) < 1e-12
# 20개 시드의 같은 비교: 시드 20개 모두에서 훈련 정확도가 줄지 않았고, 깊이 제한 없는 트리의 검증 정확도는 깊이 1보다 낮았다(이 설정의 관측)
full_lt_one = rf_gt = rf_le = 0
fr_train, fr_val, tr_val = [], [], []
for s in range(20):
    A, a = noisy(s, 80)
    B, b = noisy(1000 + s, 400)
    accs = [DecisionTreeClassifier(max_depth=d, random_state=0).fit(A, a).score(A, a) for d in (1, 2, 3, 5, None)]
    assert all(p <= q + 1e-12 for p, q in zip(accs, accs[1:]))
    one = DecisionTreeClassifier(max_depth=1, random_state=0).fit(A, a).score(B, b)
    t_full = DecisionTreeClassifier(random_state=0).fit(A, a)
    f = forest().fit(A, a)
    full_lt_one += t_full.score(B, b) < one
    rf_gt += f.score(B, b) > t_full.score(B, b)
    rf_le += f.score(B, b) <= t_full.score(B, b)
    fr_train.append(f.score(A, a)); fr_val.append(f.score(B, b)); tr_val.append(t_full.score(B, b))
    if s in (9, 16):  # 포레스트가 단일 트리보다 못하거나 같은 시드
        assert f.score(B, b) <= t_full.score(B, b)
assert (full_lt_one, rf_gt, rf_le) == (20, 18, 2)
# 포레스트도 훈련 데이터에는 잘 맞고 검증 정확도는 그보다 한참 낮다(이 설정의 시드 20개 평균)
assert min(fr_train) > 0.95 and np.mean(fr_train) - np.mean(fr_val) > 0.2

# 동점이 있으면 깊이마다 따로 학습한 트리의 훈련 정확도가 줄 수 있다: 정수 값 16행에서 random_state=0의 깊이 1~5는 0.625, 0.625, 0.8125, 0.75, 0.8125.
# 깊이 3과 4 트리는 같은 12행 노드(노드 6)에서 이득이 같은 두 질문 중 다른 것을 골랐다. random_state에 따라 달라서(시드 2는 줄지 않음) 고정 시드의 관측이다
r16 = np.random.default_rng(1620)
X16, y16 = r16.integers(0, 3, (16, 3)), r16.integers(0, 2, 16)
a16 = [DecisionTreeClassifier(max_depth=d, random_state=0).fit(X16, y16).score(X16, y16) for d in range(1, 6)]
assert a16 == [0.625, 0.625, 0.8125, 0.75, 0.8125] and a16[3] < a16[2]
a16_s2 = [DecisionTreeClassifier(max_depth=d, random_state=2).fit(X16, y16).score(X16, y16) for d in range(1, 6)]
assert all(p_ <= q_ for p_, q_ in zip(a16_s2, a16_s2[1:]))
t3, t4 = (DecisionTreeClassifier(max_depth=d, random_state=0).fit(X16, y16) for d in (3, 4))
assert t3.tree_.n_node_samples[6] == t4.tree_.n_node_samples[6] == 12
assert (t3.tree_.feature[6], t3.tree_.threshold[6]) == (0, 0.5) and (t4.tree_.feature[6], t4.tree_.threshold[6]) == (1, 1.5)
rows12 = np.where(t3.decision_path(X16).toarray()[:, 6])[0]
g0, g1 = best_gain(X16[rows12], y16[rows12], 0), best_gain(X16[rows12], y16[rows12], 1)
assert abs(g0 - g1) < 1e-12 and round(g0, 4) == 0.0069 and best_gain(X16[rows12], y16[rows12], 2) <= g0 + 1e-12  # 두 질문의 이득이 같다(동점)

# 입력(모든 특성 값)이 같은데 레이블이 다른 행이 있으면 깊이 제한이 없어도 훈련 정확도는 1이 될 수 없다. 두 행 중 하나는 틀린다. 특성이 둘 이상일 때 한 특성 값만 같으면 나눌 수 있다
assert DecisionTreeClassifier(random_state=0).fit([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0]], [0, 1, 0]).score([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0]], [0, 1, 0]) == 1.0
dup = DecisionTreeClassifier(random_state=0).fit([[0.0], [0.0], [1.0]], [0, 1, 0])
assert abs(dup.score([[0.0], [0.0], [1.0]], [0, 1, 0]) - 2 / 3) < 1e-12

# 불안정성: 10행에서 한 행을 빼면 첫 질문의 특성이 바뀐다. 두 경우 모두 첫 분할의 최고 이득에 차이가 있어(동점이 아님) random_state 30개에서 같다
X10 = np.array([[9, 3], [0, 2], [2, 8], [7, 0], [0, 8], [6, 3], [1, 6], [5, 7], [8, 4], [3, 5]], dtype=float)
y10 = np.array([0, 1, 0, 0, 0, 1, 1, 0, 1, 0])
X9, y9 = np.delete(X10, 4, 0), np.delete(y10, 4)
roots = []
for A, a, want_feature in ((X10, y10, 1), (X9, y9, 0)):
    gains = [best_gain(A, a, j) for j in (0, 1)]
    assert abs(gains[0] - gains[1]) > 0.03 and int(np.argmax(gains)) == want_feature
    roots.append({(int(t.tree_.feature[0]), float(t.tree_.threshold[0])) for t in (DecisionTreeClassifier(random_state=r).fit(A, a) for r in range(30))})
assert roots == [{(1, 6.5)}, {(0, 1.5)}]
grid = np.array([[i, j] for i in range(10) for j in range(10)], dtype=float)
assert (DecisionTreeClassifier(random_state=0).fit(X10, y10).predict(grid) != DecisionTreeClassifier(random_state=0).fit(X9, y9).predict(grid)).any()

# 기본 설정: 부트스트랩 표본을 쓰고 분할마다 기본 후보 특성 수는 sqrt(특성 수)다(특성이 2개이면 1개).
# 다만 후보가 상수 특성이라 유효한 분할이 없으면 sklearn은 후보 수를 넘어 더 찾는다: 후보 1개(max_features=1)인데 상수 열 둘이 섞인 3개 열에서도 모든 트리가 정보 있는 열로 나뉜다
assert RandomForestClassifier().bootstrap is True and RandomForestClassifier().max_features == "sqrt"
Xk = np.c_[np.ones(40), np.random.default_rng(0).uniform(-1, 1, 40), np.ones(40)]
fk = RandomForestClassifier(n_estimators=5, max_features=1, random_state=0, n_jobs=1).fit(Xk, (Xk[:, 1] > 0).astype(int))
assert all(e_.get_depth() >= 1 and e_.tree_.feature[0] == 1 for e_ in fk.estimators_) and fk.score(Xk, (Xk[:, 1] > 0).astype(int)) == 1.0
# 포레스트의 예측은 트리들의 predict_proba 평균이고(투표가 아니다) predict는 그 argmax다
f0 = forest().fit(Xt, yt)
pm = np.mean([e.predict_proba(Xt) for e in f0.estimators_], axis=0)
assert close(pm, f0.predict_proba(Xt), 1e-12) and (f0.classes_[pm.argmax(1)] == f0.predict(Xt)).all()
# 깊이 1 트리와 비교하면(시드 0) 포레스트는 훈련 정확도가 높고 검증 정확도는 낮다
assert f0.score(Xt, yt) == 1.0 and round(f0.score(Xv, yv), 3) == 0.725 and tr[0] == 0.775 and va[0] == 0.792
# 포레스트: n_jobs=1이고 random_state가 같으면 같은 예측, random_state가 다르면 격자의 예측이 달라질 수 있다
ga = np.random.default_rng(5).uniform(-1, 1, (400, 2))
assert (forest(0).fit(Xt, yt).predict(ga) == forest(0).fit(Xt, yt).predict(ga)).all()
assert any((forest(0).fit(Xt, yt).predict(ga) != forest(s).fit(Xt, yt).predict(ga)).any() for s in range(1, 10))
fr = [forest(s).fit(Xt, yt).score(Xv, yv) for s in range(10)]
assert round(min(fr), 3) == 0.7 and round(max(fr), 3) == 0.73 and min(fr) > tr_val[0]

# 특성 중요도: 줄어든 불순도가 양수일 때만 합이 1로 정규화되고 분할이 없거나 이득이 0이면 모두 0이다(아래 4점 XOR 깊이 1은 분할이 있어도 0). 이 설정(레이블을 확률 0.2로 뒤집음, 시드 10개)에서 레이블과 무관한 특성 3개가 훈련 데이터 기준으로 합 0.3 넘게 가져갔다
assert not const.feature_importances_.any() and not pure.feature_importances_.any()
noise_sums = []
for s in range(10):
    X4, y4 = noisy(s, 80, 4)
    for model in (DecisionTreeClassifier(random_state=0), forest()):
        fi = model.fit(X4, y4).feature_importances_
        assert abs(fi.sum() - 1.0) < 1e-12 and fi[1:].sum() > 0.3
        noise_sums.append(float(fi[1:].sum()))
assert min(noise_sums) > 0.3 + 0.02  # 0.3 경계에 붙은 시드가 없다
# 같은 값의 특성이 둘이면 트리의 선택은 random_state에 달렸다(동점): 레이블과 무관하게 한 열을 복사하면 두 열 중 어느 쪽을 쓰는지가 시드마다 바뀐다
r = np.random.default_rng(0)
x0 = r.uniform(-1, 1, 60)
Xc, yc = np.c_[x0, x0, r.uniform(-1, 1, 60)], (x0 > 0).astype(int)
picked = {int(DecisionTreeClassifier(max_depth=1, random_state=s).fit(Xc, yc).tree_.feature[0]) for s in range(10)}
assert picked == {0, 1}

# XOR형: 네 중심 (1,1), (-1,-1)은 0, (1,-1), (-1,1)은 1. 두 쌍의 중점이 모두 원점이라 직선 하나로는 4개 중 3개까지만 맞힌다(격자 탐색으로도 확인)
P, lab = np.array([[1, 1], [-1, -1], [1, -1], [-1, 1]], dtype=float), np.array([0, 0, 1, 1])
best = max(((s * (P @ [w0, w1] + b) > 0).astype(int) == lab).mean() for w0 in np.linspace(-3, 3, 31) for w1 in np.linspace(-3, 3, 31) for b in np.linspace(-3, 3, 31) for s in (1, -1))
assert best == 0.75
# 이 4점에서 축에 평행한 모든 첫 질문의 정보 이득은 0이라 어느 특성이 첫 질문이 되는지 정할 근거가 없다. 깊이 1 트리는 0.5, 제한 없는 트리는 1.0
assert best_gain(P, lab, 0) == 0.0 and best_gain(P, lab, 1) == 0.0
# 분할이 있어도 이득이 0이면 모두 0이다: 4점 XOR의 깊이 1 트리(분할 1개)의 중요도
assert DecisionTreeClassifier(max_depth=1, random_state=0).fit(P, lab).get_depth() == 1 and not DecisionTreeClassifier(max_depth=1, random_state=0).fit(P, lab).feature_importances_.any()
assert all(DecisionTreeClassifier(max_depth=1, random_state=s).fit(P, lab).score(P, lab) == 0.5 for s in range(10))
assert all(DecisionTreeClassifier(random_state=s).fit(P, lab).score(P, lab) == 1.0 for s in range(10))
lr_acc, tree_acc = [], []
for s in range(5):
    Xa, ya = xor(s, 100)
    Xb, yb = xor(100 + s, 400)
    lr_acc.append(LogisticRegression().fit(Xa, ya).score(Xb, yb))
    tree_acc.append(DecisionTreeClassifier(random_state=0).fit(Xa, ya).score(Xb, yb))
assert max(lr_acc) <= 0.7 and min(tree_acc) >= 0.95
Xa, ya = xor(0, 100)
Xb, yb = xor(100, 400)
assert round(LogisticRegression().fit(Xa, ya).score(Xb, yb), 3) == 0.338 and round(DecisionTreeClassifier(random_state=0).fit(Xa, ya).score(Xb, yb), 3) == 0.98

print("지니 0.375, 정보 이득 0.3, 깊이 0은 오류:", True)
print("훈련 정확도 (깊이 1, 2, 3, 5, 제한 없음)", tr, "| 검증", va)
print("시드 20개: 제한 없는 트리가 깊이 1보다 낮음", full_lt_one, "| 포레스트가 더 높음", rf_gt, "| 같거나 낮음", rf_le)
print("XOR형 네 중심의 직선 최고 정확도", best, "| 첫 질문 이득", best_gain(P, lab, 0), best_gain(P, lab, 1))
