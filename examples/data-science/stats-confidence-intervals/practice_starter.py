# 신뢰구간 직접 해 보기 (뼈대): TODO 부분을 채우세요.
from statistics import NormalDist

import numpy as np

scores = np.array([62, 71, 68, 75, 80, 59, 66, 73, 77, 84, 70, 65, 79, 72, 88, 61, 74, 69, 76, 82, 67, 78, 71, 63, 85])
rng = np.random.default_rng(7)

# TODO 1: 평균, 표본표준편차(ddof=1), 95% 구간 [아래, 위]를 소수 둘째 자리로 출력하세요. z는 NormalDist().inv_cdf(0.975)입니다.
# TODO 2: 99% 구간(inv_cdf(0.995))이 95% 구간보다 넓은지 출력하세요.
# TODO 3: 정규(50, 10)에서 크기 30 표본 20000개로 z = 1.96 구간을 만들어, 모평균 50을 덮는 비율이 0.94와 0.015 미만으로 차이 나는지 출력하세요(s를 쓴 소표본 정규 구간의 실제 커버리지는 약 0.94입니다).
# 도전: scores를 rng.choice(replace=True)로 2000번 재추출한 평균의 2.5%·97.5% 백분위수 구간 폭이 TODO 1의 폭과 1 미만으로 차이 나는지 출력하세요.
print(scores.size, rng.random(1).shape, NormalDist().inv_cdf(0.975) > 1)
