# 확률분포 직접 해 보기 (뼈대): TODO 부분을 채우세요.
from math import comb, erf, sqrt

import numpy as np

rng = np.random.default_rng(3)


def phi(z):  # 표준정규의 누적분포
    return (1 + erf(z / sqrt(2))) / 2


# TODO 1: n=5, p=0.4인 이항분포의 PMF를 k=0..5에 구해 합이 1이고 평균이 n*p인지(오차 1e-12 미만) 출력하세요.
# TODO 2: 점수가 평균 70, 표준편차 10인 정규분포를 따를 때 P(60 <= X <= 80)와 P(X >= 85)를 phi로 구해 소수 넷째 자리까지 출력하세요.
# TODO 3: rng.binomial(5, 0.4, size=100_000)의 평균이 2와 0.03 미만으로 차이 나는지 출력하세요(값은 찍지 않습니다).
# 도전: rng.normal(70, 10, size=100_000)에서 85 이상인 비율이 TODO 2의 값과 0.01 미만으로 차이 나는지 출력하세요.
print(comb(5, 2), phi(0), rng.random(1).shape)
