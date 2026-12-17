from fractions import Fraction
from itertools import product

import numpy as np

space = set(product(range(1, 7), repeat=2))
A = {w for w in space if sum(w) == 8}
B = {w for w in space if w[0] % 2 == 0}
rng = np.random.default_rng(7)

pa, pb, pab = (Fraction(len(e), len(space)) for e in (A, B, A & B))
print(pa, pb, pab)

print(pab / pb, pab == pa * pb)  # P(A|B)가 P(A)와 다르고 독립이 아니다

rolls = rng.integers(1, 7, size=100_000)  # 값은 찍지 않고 이론값 3.5 근처인지만 본다
print(abs(rolls.mean() - 3.5) < 0.05)

two = rng.integers(1, 7, size=(100_000, 2)).sum(axis=1)  # 도전: 합의 기댓값은 3.5 + 3.5
print(abs(two.mean() - 7) < 0.1)
