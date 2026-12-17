# 가설검정 직접 해 보기 (뼈대): TODO 부분을 채우세요.
from fractions import Fraction as F
from math import comb

import numpy as np

rng = np.random.default_rng(6)
a = [65, 72, 81, 69, 77]  # 그룹 a 점수
b = [58, 63, 70, 61, 66]  # 그룹 b 점수 (a와 독립인 다른 사람들)
pooled = a + b

# TODO 1: 동전 20번 중 앞면 15번 이상일 확률(H0: 시행이 독립이고 앞면 확률 1/2, 단측)과 양측 p-값을 분수로 출력하세요. 양측은 관측값이 있는 쪽 꼬리의 2배입니다(귀무분포가 대칭).
# TODO 2: 순열검정을 B = 20000번 합니다. 점수를 섞어 앞 5개를 a로 보고, 합의 차 |2·(앞 5개 합) - 전체 합|이 관측값 |sum(a) - sum(b)| 이상인 횟수 count를 세어 (count + 1) / (B + 1)을 계산하세요(크기가 같아 합의 차가 평균 차에 비례하고 정수라 비교가 정확합니다).
# TODO 3: p-값이 0.05 이하인지 출력하세요(귀무가설을 기각하는지). 이 결과가 "효과가 크다"는 뜻이 아님을 주석으로 한 줄 쓰세요.
# 도전: 가능한 배정 252개를 itertools.combinations로 모두 세어 정확한 p-값 분수를 구하고 TODO 2의 값과 0.03 미만으로 차이 나는지 출력하세요.
print(F(1, 2), comb(5, 2), rng.random(1).shape, len(pooled))
