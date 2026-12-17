# 선형회귀 직접 해 보기 (뼈대): TODO 부분을 채우세요.
import numpy as np
from sklearn.linear_model import LinearRegression

hours = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])  # 공부 시간
score = np.array([52.0, 55.0, 61.0, 64.0, 70.0, 72.0, 79.0, 83.0, 85.0, 92.0])  # 시험 점수
test = np.array([2, 5, 8])  # 직접 정한 테스트 번호. 나머지 7개가 훈련
train = np.array([0, 1, 3, 4, 6, 7, 9])
A = np.column_stack([hours[train], np.ones(len(train))])  # 완성된 설계 행렬: 시간 열과 절편 열

def r2(y, pred):  # 완성된 함수: 평가하는 y 자신의 평균을 기준으로 한 R²
    return 1 - float(((y - pred) ** 2).sum()) / float(((y - y.mean()) ** 2).sum())

# TODO 1: np.linalg.lstsq(A, score[train], rcond=None)[0]로 (기울기, 절편)을 구해 소수 둘째 자리로 찍으세요.
# TODO 2: LinearRegression으로 같은 직선을 구하고(X는 2차원) np.allclose(..., rtol=0, atol=1e-8)로 TODO 1과 절대 차이 1e-8 안인지 찍으세요(rtol=0이 없으면 상대 오차도 함께 쓰입니다).
# TODO 3: 테스트 세트의 MSE와 r2를 셋째 자리로 찍고, 훈련 평균 예측기의 테스트 r2도 찍으세요.
# 도전: fit_intercept=True와 False로 훈련 잔차(레이블 - 예측)의 합을 구해 어느 쪽의 잔차 합 절댓값이 1e-9 미만인지 찍으세요.
print(A.shape, r2(score[test], score[test]))
