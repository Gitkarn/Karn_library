# 로지스틱 회귀 직접 해 보기 (뼈대): TODO 부분을 채우세요.
import numpy as np
from sklearn.linear_model import LogisticRegression

dist = np.array([0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 3.2, 3.6, 4.0, 4.4])  # 집에서 역까지 거리(km)
walk = np.array([1, 1, 1, 0, 1, 1, 0, 0, 1, 0])  # 걸어서 가면 1, 버스를 타면 0

def sigmoid(z):  # 완성된 함수
    return 1 / (1 + np.exp(-z))

def descend(x, y, lr, steps):  # 완성된 함수: 16강의 경사하강법, 기울기는 Aᵀ(p - y)/n
    A = np.column_stack([x, np.ones(len(x))])
    t = np.zeros(2)
    for _ in range(steps):
        t = t - lr * A.T @ (sigmoid(A @ t) - y) / len(y)
    return t

# TODO 1: w = -2.0, b = 3.0일 때 dist의 z = w·x + b를 구하고, z >= 0이면 1인 예측 클래스를 찍으세요.
# TODO 2: 같은 w, b에서 레이블 walk에 대한 평균 교차 엔트로피를 직접 구해 셋째 자리로 찍으세요. p = sigmoid(z)이고 손실은 -mean(y·ln p + (1-y)·ln(1-p))입니다.
# TODO 3: descend(dist, walk, 0.1, 20000)으로 (w, b)를 구해 둘째 자리로 찍고 기울기의 부호와 결정 경계 -b/w를 첫째 자리로 찍으세요.
# TODO 4: LogisticRegression(alpha=0.0, max_iter=1000)을 dist[:, None]에 맞춰 예측 클래스가 TODO 3의 z >= 0 판정과 모두 같은지 찍으세요.
# 도전: 기본값 LogisticRegression()의 기울기 절댓값이 TODO 3보다 작은지 찍으세요.
print(dist.shape, walk.mean())
