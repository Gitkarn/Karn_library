# 시드를 고정한 난수, 몬테카를로 시뮬레이션, 행렬 곱, 연립방정식
import numpy as np

np.set_printoptions(precision=3, suppress=True)  # 보이는 자릿수만 고정한다

rng = np.random.default_rng(2024)  # 같은 시드·호출 순서·NumPy 빌드와 환경에서 같은 수열이 나온다
u = rng.random(5)  # [0, 1) 균등 난수. 값 자체는 버전마다 다를 수 있어 찍지 않는다
print(u.shape, bool(u.min() >= 0 and u.max() < 1))  # 모양과 범위만 확인한다
first = np.random.default_rng(7).integers(1, 7, size=4)  # 1 이상 7 미만
again = np.random.default_rng(7).integers(1, 7, size=4)  # 같은 시드로 새로 만들면 처음부터 같은 수열
print(np.array_equal(first, again), bool(first.min() >= 1 and first.max() <= 6))

n = 100_000
x, y = rng.random((2, n))  # 정사각형 [0, 1)^2 안의 점 n개
pi_est = 4 * np.mean(x**2 + y**2 < 1)  # 사분원 안에 든 비율 x 4가 pi에 가깝다
print(abs(pi_est - np.pi) < 0.05)  # 값이 아니라 허용 오차로 확인한다
rolls = rng.integers(1, 7, size=60_000)  # 주사위 6만 번
faces, counts = np.unique(rolls, return_counts=True)  # 4강의 unique
print(faces, bool(np.all(np.abs(counts - 10_000) < 1_000)), abs(rolls.mean() - 3.5) < 0.1)

A = np.array([[2, 1], [1, 3]])  # shape (2, 2)
B = np.array([[1, 0, 2], [0, 1, 3]])  # shape (2, 3)
print(A * A, A @ A)  # *는 요소별, @는 행렬 곱
print((A @ B).shape, B.T.shape)  # (2, 2) @ (2, 3) -> (2, 3), 전치는 (3, 2)
try:
    B @ A  # (2, 3) @ (2, 2): 안쪽 3과 2가 다르다
except ValueError as e:
    print(type(e).__name__)

b = np.array([3, 5])  # 2x + y = 3, x + 3y = 5
sol = np.linalg.solve(A, b)  # 정수를 넣어도 결과는 실수
print(sol, sol.dtype, np.allclose(A @ sol, b))  # 실수는 ==가 아니라 allclose로 비교한다
try:
    np.linalg.solve(np.array([[1, 2], [2, 4]]), b)  # 둘째 행이 첫 행의 2배라 해가 하나로 정해지지 않는다
except np.linalg.LinAlgError as e:
    print(type(e).__name__)
