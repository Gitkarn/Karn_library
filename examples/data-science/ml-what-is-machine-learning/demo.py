# 머신러닝 첫걸음: 특성과 레이블, 가장 단순한 예측기(평균·다수결), 훈련·검증·테스트 분리
import numpy as np

area = np.array([30.0, 35.0, 42.0, 50.0, 55.0, 63.0, 70.0, 78.0, 85.0, 95.0])  # 특성: 집 면적(m²), 면적 순
price = np.array([1.4, 1.8, 2.0, 2.5, 2.7, 3.1, 3.5, 4.0, 4.3, 4.8])  # 레이블: 가격(수치) -> 회귀 문제
links = np.array([0, 1, 5, 0, 3, 7, 1, 0, 4, 6])  # 특성: 메일 속 링크 수
spam = np.array([0, 0, 1, 0, 0, 1, 0, 0, 1, 1])  # 레이블: 스팸이면 1(범주) -> 분류 문제
print(area.shape, price.shape, links.shape, spam.shape)  # 표본 10개, 특성 하나씩

def mse(y, pred):  # 평균제곱오차(16강의 손실)
    return float(((y - pred) ** 2).mean())

# 가장 단순한 예측기: 회귀는 훈련 레이블의 평균, 분류는 가장 많은 레이블(다수결). 입력 특성은 보지 않는다.
c = price.mean()
print("평균 예측기 MSE", round(mse(price, c), 3), "분산", round(float(price.var()), 3))  # 자기 훈련 데이터에서 평균 예측기의 MSE는 분산이고 반올림한 두 값이 같다
major = int(np.bincount(spam).argmax())  # 0과 1 중 많은 쪽(같으면 작은 쪽)
print("다수결", major, "정확도", float((spam == major).mean()))  # 0.6: 모델이 넘어야 할 기준선

# 순서대로 자르기: 데이터가 면적 순이라 테스트가 비싼 집에 치우친다
tr, te = np.arange(6), np.arange(6, 10)
print("순서대로 자르면 평균", round(float(price[tr].mean()), 2), round(float(price[te].mean()), 2),
      "테스트 MSE", round(mse(price[te], price[tr].mean()), 2))

# 시드를 고정한 permutation으로 섞어 6/2/2로 나눈다(어느 집이 어디로 가는지는 시드와 NumPy 버전에 달려 있어 찍지 않는다)
perm = np.random.default_rng(0).permutation(10)
train, val, test = perm[:6], perm[6:8], perm[8:]
print(len(train), len(val), len(test), "겹침 없고 빠짐 없음", len(set(train) | set(val) | set(test)) == 10)
c = price[train].mean()  # 훈련 평균으로 테스트를 예측
gap = mse(price[test], c) - float(price[test].var())  # 항등식: MSE = 테스트 분산 + (테스트 평균 - c)²
print("항등식", abs(gap - (price[test].mean() - c) ** 2) < 1e-12, "테스트 MSE >= 분산", gap >= 0)
