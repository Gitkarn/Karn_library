import numpy as np
from sklearn.linear_model import LinearRegression

hours = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
score = np.array([52.0, 55.0, 61.0, 64.0, 70.0, 72.0, 79.0, 83.0, 85.0, 92.0])
test = np.array([2, 5, 8])
train = np.array([0, 1, 3, 4, 6, 7, 9])
A = np.column_stack([hours[train], np.ones(len(train))])

def r2(y, pred):
    return 1 - float(((y - pred) ** 2).sum()) / float(((y - y.mean()) ** 2).sum())

ls = np.linalg.lstsq(A, score[train], rcond=None)[0]
print("lstsq", ls.round(2))

model = LinearRegression().fit(hours[train, None], score[train])
print("같은 직선", np.allclose([*model.coef_, model.intercept_], ls, rtol=0, atol=1e-8))

pred = model.predict(hours[test, None])
print("테스트 MSE", round(float(((score[test] - pred) ** 2).mean()), 3), "R²", round(r2(score[test], pred), 3))
print("훈련 평균 예측기의 R²", round(r2(score[test], np.full(3, score[train].mean())), 3))

for fit_intercept in (True, False):  # 도전
    m = LinearRegression(fit_intercept=fit_intercept).fit(hours[train, None], score[train])
    total = float((score[train] - m.predict(hours[train, None])).sum())
    print("절편", fit_intercept, "잔차 합의 절댓값이 1e-9 미만", abs(total) < 1e-9)
