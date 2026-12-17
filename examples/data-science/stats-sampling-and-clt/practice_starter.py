# 표본평균 직접 해 보기 (뼈대): TODO 부분을 채우세요.
import numpy as np

rng = np.random.default_rng(5)
faces = np.arange(1, 7)  # 모집단: 공정한 주사위 한 개의 눈 여섯 값(같은 확률)

# TODO 1: 모평균 mu와 모표준편차 sigma(ddof=0)를 faces로 구하고, 크기 25 표본평균의 표준오차 sigma / 5까지 소수 넷째 자리로 출력하세요.
# TODO 2: rng.integers(1, 7, size=(20_000, 25)).mean(axis=1)의 평균이 mu와, 표준편차가 표준오차와 각각 0.02 미만으로 차이 나는지 출력하세요(값은 찍지 않습니다).
# TODO 3: 같은 방법으로 크기 100 표본평균의 표준편차가 sigma / 10과 0.01 미만으로 차이 나는지 출력하세요.
# 도전: 크기 25 표본평균 중 mu에서 표준오차의 2배 안에 든 비율이 0.95와 0.02 미만으로 차이 나는지 출력하세요.
print(faces.sum(), faces.shape, rng.random(1).shape)
