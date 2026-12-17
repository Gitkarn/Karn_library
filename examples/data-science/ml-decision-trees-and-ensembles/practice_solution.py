# 결정 트리 직접 해 보기 (답안)
import numpy as np
from sklearn.tree import DecisionTreeClassifier

x = np.arange(1, 11, dtype=float).reshape(-1, 1)
y = np.array([0, 0, 0, 1, 0, 1, 1, 1, 1, 1])

def gini(labels):
    p = np.bincount(labels, minlength=2) / len(labels)
    return 1 - float((p ** 2).sum())

gains = {}
for i in range(1, 10):  # 앞 i개는 왼쪽 노드, 나머지는 오른쪽 노드 (질문 x <= i + 0.5)
    gains[i + 0.5] = gini(y) - (i * gini(y[:i]) + (10 - i) * gini(y[i:])) / 10
best = max(gains, key=gains.get)
print("정보 이득이 가장 큰 t", best, round(gains[best], 3), "| t=3.5의 정보 이득", round(gains[3.5], 3))
stump = DecisionTreeClassifier(max_depth=1, random_state=0).fit(x, y)
print("깊이 1 트리의 첫 질문 임계값", float(stump.tree_.threshold[0]), "| 손계산과 같음", float(stump.tree_.threshold[0]) == best)
full = DecisionTreeClassifier(random_state=0).fit(x, y)
print("깊이 제한 없는 트리: 훈련 정확도", full.score(x, y), "잎", int(full.get_n_leaves()))
x2, y2 = np.vstack([x, [[5.0]]]), np.r_[y, 1]  # 같은 x=5.0에 레이블 0과 1이 함께 있다
print("같은 x에 다른 레이블이 있을 때 훈련 정확도", round(DecisionTreeClassifier(random_state=0).fit(x2, y2).score(x2, y2), 3))
