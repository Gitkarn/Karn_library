import numpy as np

p = np.array([1, 2, 2])
q = np.array([2, 0, -1])
prices = np.array([[3, 5], [4, 2]])
qty = np.array([2, 3])
M = np.array([[1, 1], [0, 1]])
N = np.array([[1, 0], [1, 1]])

print(np.linalg.norm(p), round(float(np.linalg.norm(q)), 3), p @ q)  # p의 L2 노름 3.0, q의 노름 2.236, 내적 2 + 0 - 2 = 0
print("직교" if p @ q == 0 else "직교 아님")

total = prices @ qty  # (2, 2) @ (2,) -> (2,): 행마다 qty와의 내적
print(total, total.shape, total[0] == np.dot(prices[0], qty))

print(M @ N, N @ M, np.array_equal(M @ N, N @ M))

z = np.array([0, 0, 0])
for name, w in (("z", z), ("q", q)):  # 영벡터에서는 각도가 정의되지 않는다
    n = np.linalg.norm(p) * np.linalg.norm(w)
    print(name, "정의되지 않음" if n == 0 else round(float(p @ w / n), 3))
