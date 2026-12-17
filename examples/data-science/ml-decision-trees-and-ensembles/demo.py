# 결정 트리와 앙상블: 지니 불순도 손계산, 깊이별 훈련·검증 정확도, 트리의 불안정성, 랜덤 포레스트, XOR형 데이터
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.tree import DecisionTreeClassifier

def gini(y):  # 지니 불순도 = 1 - (각 클래스 비율의 제곱합). 한 클래스뿐인 노드는 0
    p = np.bincount(y, minlength=2) / len(y)
    return 1 - float((p ** 2).sum())

x = np.arange(1, 9, dtype=float).reshape(-1, 1)
y = np.array([0, 0, 0, 1, 1, 1, 0, 1])
left, right = y[:3], y[3:]  # 질문 "x <= 3.5"로 나눈 두 노드
gain = gini(y) - (3 * gini(left) + 5 * gini(right)) / 8  # 정보 이득 = 부모 불순도 - 자식 불순도의 가중 평균
print("지니: 부모", gini(y), "왼쪽", gini(left), "오른쪽", round(gini(right), 2), "| 정보 이득", round(gain, 2))
stump = DecisionTreeClassifier(max_depth=1, random_state=0).fit(x, y)
print("깊이 1 트리의 첫 질문: x <=", float(stump.tree_.threshold[0]), "| x=2, 6의 예측", stump.predict([[2.0], [6.0]]).tolist())

def noisy(seed, n, p=2):  # 첫 특성이 0보다 큰지로 정한 레이블을 각각 확률 0.2로 뒤집은 데이터. 나머지 특성은 레이블과 무관
    r = np.random.default_rng(seed)
    X = r.uniform(-1, 1, (n, p))
    return X, ((X[:, 0] > 0) ^ (r.random(n) < 0.2)).astype(int)

Xt, yt = noisy(0, 80)
Xv, yv = noisy(1000, 400)
for d in (1, 2, 3, 5, None):  # max_depth=None은 깊이 제한이 없다
    m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(Xt, yt)
    print("max_depth", d, "| 훈련 정확도", round(accuracy_score(yt, m.predict(Xt)), 3), "검증 정확도", round(accuracy_score(yv, m.predict(Xv)), 3))
dup = DecisionTreeClassifier(random_state=0).fit([[0.0], [0.0], [1.0]], [0, 1, 0])  # 입력이 같은데 레이블이 다른 행
print("입력이 같은데 레이블이 다른 행이 있으면 깊이 제한이 없어도 훈련 정확도", round(dup.score([[0.0], [0.0], [1.0]], [0, 1, 0]), 3))

r16 = np.random.default_rng(1620)  # 정수 값(0~2)이라 이득이 같은 질문이 생길 수 있는 16행
X16, y16 = r16.integers(0, 3, (16, 3)), r16.integers(0, 2, 16)
t3, t4 = (DecisionTreeClassifier(max_depth=d, random_state=0).fit(X16, y16) for d in (3, 4))
print("동점이 있는 16행, 깊이 1~5의 훈련 정확도", [DecisionTreeClassifier(max_depth=d, random_state=0).fit(X16, y16).score(X16, y16) for d in range(1, 6)])
print("12행 노드의 첫 질문: 깊이 3 트리 x%d <= %.1f, 깊이 4 트리 x%d <= %.1f" % (t3.tree_.feature[6], t3.tree_.threshold[6], t4.tree_.feature[6], t4.tree_.threshold[6]))

X10 = np.array([[9, 3], [0, 2], [2, 8], [7, 0], [0, 8], [6, 3], [1, 6], [5, 7], [8, 4], [3, 5]], dtype=float)
y10 = np.array([0, 1, 0, 0, 0, 1, 1, 0, 1, 0])
for name, A, b in (("10행", X10, y10), ("5번째 행을 뺀 9행", np.delete(X10, 4, 0), np.delete(y10, 4))):
    t = DecisionTreeClassifier(random_state=0).fit(A, b)
    print(name, "| 첫 질문: x%d <= %.1f" % (t.tree_.feature[0], t.tree_.threshold[0]), "| 훈련 정확도", t.score(A, b))

tree = DecisionTreeClassifier(random_state=0).fit(Xt, yt)
forest = RandomForestClassifier(n_estimators=25, random_state=0, n_jobs=1).fit(Xt, yt)  # 부트스트랩 표본으로 만든 트리 25개의 클래스 확률 평균
print("단일 트리 훈련", round(tree.score(Xt, yt), 3), "검증", round(tree.score(Xv, yv), 3), "| 포레스트 훈련", round(forest.score(Xt, yt), 3), "검증", round(forest.score(Xv, yv), 3))
seeds = []
for s in range(20):  # 같은 설정을 시드 20개의 데이터로 되풀이한다
    A, a = noisy(s, 80)
    B, b = noisy(1000 + s, 400)
    one = DecisionTreeClassifier(max_depth=1, random_state=0).fit(A, a).score(B, b)
    full = DecisionTreeClassifier(random_state=0).fit(A, a).score(B, b)
    rf = RandomForestClassifier(n_estimators=25, random_state=0, n_jobs=1).fit(A, a).score(B, b)
    seeds.append((one, full, rf))
one, full, rf = np.array(seeds).T
print("시드 20개: 제한 없는 트리가 깊이 1보다 낮은 검증 정확도", int((full < one).sum()), "| 포레스트가 단일 트리보다 높은 시드", int((rf > full).sum()), "| 같거나 낮은 시드", int((rf <= full).sum()))
fr = [RandomForestClassifier(n_estimators=25, random_state=s, n_jobs=1).fit(Xt, yt).score(Xv, yv) for s in range(10)]
print("포레스트의 random_state 10개에 따른 검증 정확도 범위", round(min(fr), 3), "~", round(max(fr), 3))

X4, y4 = noisy(0, 80, 4)  # 특성 0만 레이블과 관련 있고 특성 1~3은 잡음
t4 = DecisionTreeClassifier(random_state=0).fit(X4, y4)
f4 = RandomForestClassifier(n_estimators=25, random_state=0, n_jobs=1).fit(X4, y4)
print("잡음 특성 3개의 중요도 합: 단일 트리", round(float(t4.feature_importances_[1:].sum()), 2), "포레스트", round(float(f4.feature_importances_[1:].sum()), 2))

def xor(seed, n):  # 네 군집(중심 ±1, 표준편차 0.3), 두 특성의 부호가 다르면 클래스 1
    r = np.random.default_rng(seed)
    c = r.integers(0, 2, (n, 2))
    return np.where(c == 1, 1.0, -1.0) + 0.3 * r.standard_normal((n, 2)), (c[:, 0] != c[:, 1]).astype(int)

Xa, ya = xor(0, 100)
Xb, yb = xor(100, 400)
print("XOR형 검증 정확도: 로지스틱 회귀", round(LogisticRegression().fit(Xa, ya).score(Xb, yb), 3), "| 트리", round(DecisionTreeClassifier(random_state=0).fit(Xa, ya).score(Xb, yb), 3))
