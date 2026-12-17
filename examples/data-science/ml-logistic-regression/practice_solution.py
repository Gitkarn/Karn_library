import numpy as np
from sklearn.linear_model import LogisticRegression

dist = np.array([0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 3.2, 3.6, 4.0, 4.4])
walk = np.array([1, 1, 1, 0, 1, 1, 0, 0, 1, 0])

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def descend(x, y, lr, steps):
    A = np.column_stack([x, np.ones(len(x))])
    t = np.zeros(2)
    for _ in range(steps):
        t = t - lr * A.T @ (sigmoid(A @ t) - y) / len(y)
    return t

z = -2.0 * dist + 3.0
print("예측 클래스", (z >= 0).astype(int).tolist())

p = sigmoid(z)
print("교차 엔트로피", round(float(-(walk * np.log(p) + (1 - walk) * np.log(1 - p)).mean()), 3))

w, b = descend(dist, walk, 0.1, 20000)
print("w, b =", round(w, 2), round(b, 2), "| 기울기 부호", int(np.sign(w)), "| 결정 경계", round(-b / w, 1), "km")

m0 = LogisticRegression(alpha=0.0, max_iter=1000).fit(dist[:, None], walk)
print("scikit-learn과 예측 클래스 일치", bool((m0.predict(dist[:, None]) == (w * dist + b >= 0)).all()))

m1 = LogisticRegression().fit(dist[:, None], walk)  # 도전
print("기본 alpha의 기울기가 작음", abs(m1.coef_[0, 0]) < abs(w))
