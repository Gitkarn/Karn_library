# 확률 기초 직접 해 보기 (뼈대): TODO 부분을 채우세요.
from fractions import Fraction
from itertools import product

import numpy as np

space = set(product(range(1, 7), repeat=2))  # 주사위 두 개의 표본공간(36개)
A = {w for w in space if sum(w) == 8}  # 합이 8
B = {w for w in space if w[0] % 2 == 0}  # 첫 주사위가 짝수
rng = np.random.default_rng(7)


# TODO 1: P(A), P(B), P(A∩B)를 Fraction(len(사건), len(space))로 구해 출력하세요.
# TODO 2: P(A|B) = P(A∩B) / P(B)를 구하고, A와 B가 독립인지(P(A∩B) == P(A) * P(B)) 출력하세요.
# TODO 3: rng.integers(1, 7, size=100_000)의 평균이 3.5와 0.05 미만으로 차이 나는지 출력하세요(값은 찍지 않습니다).
# 도전: rng.integers(1, 7, size=(100_000, 2)).sum(axis=1)의 평균이 7과 0.1 미만으로 차이 나는지 출력하세요.
print(len(space), len(A), len(B), rng.random(1).shape)
