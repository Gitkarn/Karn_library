from fractions import Fraction as F
from itertools import combinations
from math import comb

import numpy as np

rng = np.random.default_rng(6)
a = [65, 72, 81, 69, 77]
b = [58, 63, 70, 61, 66]
pooled = a + b

tail = F(sum(comb(20, k) for k in range(15, 21)), 2**20)
print(tail, 2 * tail)

total, obs = sum(pooled), abs(sum(a) - sum(b))  # 크기가 같아 합의 차가 평균 차에 비례하고, 정수라 비교가 정확하다
B = 20_000
count = sum(abs(2 * rng.permutation(pooled)[:5].sum() - total) >= obs for _ in range(B))  # 섞어서 앞 5개를 a로 본다
p = (count + 1) / (B + 1)  # +1: 관측한 배정도 순열 하나이므로 p-값이 0이 될 수 없다
print(p <= 0.05)  # H0 기각 여부(p ≤ α). p-값은 효과의 크기가 아니라 H0 아래에서 이만큼 극단적일 확률이다

exact = F(sum(abs(2 * sum(g) - total) >= obs for g in combinations(pooled, 5)), comb(10, 5))  # 도전: 배정 252개 전부
print(exact, abs(p - float(exact)) < 0.03)
