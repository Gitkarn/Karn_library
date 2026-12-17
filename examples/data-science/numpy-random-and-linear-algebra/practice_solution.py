import numpy as np

np.set_printoptions(precision=3, suppress=True)  # 보이는 자릿수만 고정한다

rng = np.random.default_rng(123)
n = 60_000
qty = np.array([[2, 0, 1], [1, 3, 0]])
price = np.array([3, 5, 2])
coef = np.array([[1, 2], [3, -1]])
rhs = np.array([5, 1])

rolls = rng.integers(1, 7, size=(n, 2))  # n번, 주사위 두 개
seven = np.mean(rolls.sum(axis=1) == 7)  # 합이 7인 비율(참의 비율은 mean)
print(abs(seven - 1 / 6) < 0.02)  # 값이 아니라 이론값 근처인지만 확인한다

total = qty @ price  # (2, 3) @ (3,) -> (2,)
print(total, total.shape)

sol = np.linalg.solve(coef, rhs)  # 정수 입력이어도 결과는 실수
print(sol, np.allclose(coef @ sol, rhs))

# 도전: (3,) @ (2, 3)은 안쪽이 3과 2라 ValueError, 전치해 (3,) @ (3, 2)로 맞추면 (2,)
print(price @ qty.T)
