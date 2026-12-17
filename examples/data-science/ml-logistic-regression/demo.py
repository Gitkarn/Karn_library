# 로지스틱 회귀: 시그모이드로 확률을 만들고, 교차 엔트로피를 경사하강법으로 줄인 뒤 scikit-learn과 비교한다
import numpy as np
from sklearn.linear_model import LogisticRegression

hours = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.2, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0])  # 특성: 공부 시간
passed = np.array([0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1])  # 레이블: 합격 1, 불합격 0 (0과 1로 부호화)
train = np.array([0, 2, 3, 4, 6, 8, 9, 10, 11])  # 직접 정한 번호. 나머지 셋이 테스트
test = np.array([1, 5, 7])
x, y = hours[train], passed[train]

def sigmoid(z):  # 1 / (1 + e^-z). 이 예의 |z|는 작아 exp가 넘치지 않는다
    return 1 / (1 + np.exp(-z))

def log_loss(y, z):  # 교차 엔트로피의 평균. -ln σ(z) = logaddexp(0, -z)라서 z에서 바로 계산하면 log(0)이 나오지 않는다
    return float((y * np.logaddexp(0, -z) + (1 - y) * np.logaddexp(0, z)).mean())

print("σ(0) =", sigmoid(0.0), "| w=0, b=0이면 모든 확률이 0.5라 손실", round(log_loss(y, np.zeros(len(y))), 3))

def descend(x, y, lr, steps):  # 16강의 경사하강법. 손실의 기울기는 Aᵀ(p - y)/n (A의 둘째 열은 절편용 1)
    A = np.column_stack([x, np.ones(len(x))])
    t = np.zeros(2)
    for _ in range(steps):
        t = t - lr * A.T @ (sigmoid(A @ t) - y) / len(y)
    return t

w, b = descend(x, y, 0.1, 20000)
print("w, b =", round(w, 2), round(b, 2), "| 훈련 손실", round(log_loss(y, w * x + b), 3))
print("결정 경계 x = -b/w ≈", round(-b / w, 1), "시간")

pred = (w * hours[test] + b >= 0).astype(int)  # z >= 0 이면 1 (p >= 0.5와 같은 판정을 z에서 바로 한다)
print("테스트 예측", pred.tolist(), "레이블", passed[test].tolist(), "정확도", round(float((pred == passed[test]).mean()), 2))

m0 = LogisticRegression(alpha=0.0, max_iter=1000).fit(x[:, None], y)  # 규제 없음
print("alpha=0: 직접 구한 값과 절대 차이 1e-3 안", np.allclose([m0.coef_[0, 0], m0.intercept_[0]], [w, b], rtol=0, atol=1e-3))
m1 = LogisticRegression().fit(x[:, None], y)  # 기본값 alpha=1.0 (규제 있음)
print("기본 alpha: 기울기 부호 같음", np.sign(m1.coef_[0, 0]) == np.sign(w), "| 기울기가 작아짐", abs(m1.coef_[0, 0]) < abs(w))
same = (m0.predict(hours[:, None]) == m1.predict(hours[:, None])).all() and (m1.predict(hours[:, None]) == (w * hours + b >= 0)).all()
print("12개 전부 예측 클래스 일치(세 모델)", bool(same))

xs, ys = np.array([1.0, 2.0, 3.0, 4.0]), np.array([0, 0, 1, 1])  # 선형 분리 가능한 데이터: 규제가 없으면 최솟값이 없다
sizes = [float(np.linalg.norm(descend(xs, ys, 0.5, n))) for n in (1000, 5000, 20000)]
print("분리 가능, 규제 없음: 단계가 늘수록 (w, b)의 크기가 커짐", sizes[0] < sizes[1] < sizes[2])
