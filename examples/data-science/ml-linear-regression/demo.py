# 선형회귀: 최소제곱 직선을 정규방정식, lstsq, 경사하강법, scikit-learn으로 구하고 테스트 세트로 평가한다
import numpy as np
from sklearn.linear_model import LinearRegression

area = np.array([30.0, 35.0, 42.0, 50.0, 55.0, 63.0, 70.0, 78.0, 85.0, 95.0, 40.0, 60.0])  # 면적
age = np.array([20.0, 8.0, 15.0, 5.0, 12.0, 3.0, 18.0, 10.0, 6.0, 2.0, 25.0, 9.0])  # 건물 연식
tag = np.array([0.0, 3.0, 0.0, 0.0, 2.0, 1.0, 0.0, 1.0, 1.0, 2.0, 0.0, 1.0])  # 가격과 관계없이 붙인 번호
price = np.array([1.2, 1.9, 1.7, 2.7, 2.6, 3.4, 2.9, 3.6, 4.3, 4.9, 1.5, 3.2])  # 레이블
test = np.array([1, 4, 7, 10])  # 테스트 번호를 직접 정했다. 나머지 8개가 훈련
train = np.array([i for i in range(12) if i not in test])
print(len(train), len(test))

def design(x):  # 열 하나 + 1로 채운 절편 열
    return np.column_stack([x, np.ones(len(x))])

A, y = design(area[train]), price[train]
ne = np.linalg.solve(A.T @ A, A.T @ y)  # 정규방정식 AᵀA·θ = Aᵀy (AᵀA가 가역일 때)
ls = np.linalg.lstsq(A, y, rcond=None)[0]  # 최소제곱 전용 풀이
print("정규방정식", ne.round(3), "lstsq", ls.round(3), np.allclose(ne, ls, rtol=0, atol=1e-8))

def descend(A, y, lr, steps):  # 16강의 경사하강법: MSE의 기울기 2·Aᵀ(Aθ - y)/n
    t = np.zeros(A.shape[1])
    for _ in range(steps):
        t = t - lr * 2 * A.T @ (A @ t - y) / len(y)
        if np.abs(t).max() > 1e12:  # 넘침 경고를 피하려고 발산하면 멈춘다
            return None
    return t

print("표준화 전 lr 0.1:", "발산" if descend(A, y, 0.1, 100) is None else "수렴")
m, s = area[train].mean(), area[train].std()
t = descend(design((area[train] - m) / s), y, 0.1, 200)  # 훈련 평균·표준편차로 표준화한 면적
gd = np.array([t[0] / s, t[1] - t[0] * m / s])  # 원래 면적의 w, b로 되돌린다
print("표준화 뒤 경사하강법", gd.round(3), np.allclose(gd, ls, rtol=0, atol=1e-6))

model = LinearRegression().fit(area[train, None], y)  # X는 (표본 수, 특성 수) 2차원
print("sklearn", model.coef_.round(3), round(float(model.intercept_), 3), np.allclose([*model.coef_, model.intercept_], ls, rtol=0, atol=1e-8))
print("훈련 잔차 합의 절댓값이 1e-9 미만", abs(float((y - model.predict(area[train, None])).sum())) < 1e-9)

def metrics(yt, p):  # 평가하는 세트 자신의 평균을 기준으로 한 R² = 1 - SS_res / SS_tot
    sse = float(((yt - p) ** 2).sum())
    return sse / len(yt), 1 - sse / float(((yt - yt.mean()) ** 2).sum())

pt = model.predict(area[test, None])
mse_t, r2_t = metrics(price[test], pt)
print("테스트 MSE", round(mse_t, 3), "R²", round(r2_t, 3), "score와 허용 오차 안에서 같다", abs(r2_t - model.score(area[test, None], price[test])) < 1e-12)
print("훈련 평균 예측기의 테스트 R²", round(metrics(price[test], np.full(4, y.mean()))[1], 3))

def run(*cols):  # 특성 열을 더 넣어 같은 분리로 훈련 R²와 테스트 R²를 본다
    X = np.column_stack(cols)
    mm = LinearRegression().fit(X[train], y)
    return mm.coef_.round(3).tolist(), round(mm.score(X[train], y), 3), round(mm.score(X[test], price[test]), 3)

print("면적", run(area)[1:], "면적+연식", run(area, age), "면적+번호", run(area, tag)[1:])
