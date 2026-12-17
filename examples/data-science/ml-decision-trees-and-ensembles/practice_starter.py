# 결정 트리 직접 해 보기 (뼈대): TODO 부분을 채우세요.
import numpy as np
from sklearn.tree import DecisionTreeClassifier

x = np.arange(1, 11, dtype=float).reshape(-1, 1)
y = np.array([0, 0, 0, 1, 0, 1, 1, 1, 1, 1])

def gini(labels):  # 완성된 함수: 지니 불순도
    p = np.bincount(labels, minlength=2) / len(labels)
    return 1 - float((p ** 2).sum())

# TODO 1: 질문 "x <= t"의 t = 1.5, 2.5, ..., 9.5마다 정보 이득(부모 지니 - 두 자식 지니의 가중 평균)을 구하고, 가장 큰 t를 찍으세요.
# TODO 2: DecisionTreeClassifier(max_depth=1, random_state=0)의 첫 질문 임계값을 찍어 TODO 1과 같은지 확인하세요.
# TODO 3: 깊이 제한이 없는 트리(random_state=0)의 훈련 정확도와 잎 수(get_n_leaves())를 찍으세요.
# TODO 4: (x=5.0, y=1) 행을 하나 더하면(x=5.0, y=0인 행이 이미 있습니다) 깊이 제한이 없어도 훈련 정확도가 1.0 아래인지 확인하세요.
print(len(x), int(y.sum()), gini(y))
