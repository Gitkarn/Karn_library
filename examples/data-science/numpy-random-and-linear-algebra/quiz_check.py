# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 난수는 값을 단언하지 않고 모양·범위·재현성·이론값 근처 같은 성질만 확인한다(같은 시드의 값은 NumPy 버전 사이에서 같다고 보장되지 않는다).
import numpy as np

rolls = np.random.default_rng(1).integers(1, 7, size=600)  # Q1: 4강 복습
faces, counts = np.unique(rolls, return_counts=True)
assert counts.sum() == rolls.size == 600 and faces.tolist() == [1, 2, 3, 4, 5, 6]
assert np.unique(np.zeros((2, 3), dtype=int), return_counts=True)[1].sum() == 6  # 다차원이면 원소 수

# 재현성: 같은 시드로 새로 만들면 처음부터 같은 수열(같은 프로세스 안에서 확인)
for draw in (lambda g: g.random(100), lambda g: g.integers(0, 10, size=100), lambda g: g.normal(0, 1, size=100)):
    assert np.array_equal(draw(np.random.default_rng(5)), draw(np.random.default_rng(5)))  # Q2
assert not np.array_equal(np.random.default_rng(5).random(100), np.random.default_rng(6).random(100))
g = np.random.default_rng(5)
first, second = g.random(100), g.random(100)
assert not np.array_equal(first, second)                # 이어서 뽑으면 이어지는 다른 값
assert np.array_equal(first, np.random.default_rng(5).random(100))  # 새로 만들면 처음부터
np.random.seed(99)                                      # 옛 방식의 전역 상태는 default_rng와 별개다
assert np.array_equal(np.random.default_rng(5).random(100), first)
legacy = np.random.random(3)
np.random.seed(99)
assert np.array_equal(np.random.random(3), legacy)      # 옛 함수는 전역 상태 하나를 쓴다

# 모양, 범위, 이론값 근처(허용 오차는 표준오차의 열 배 이상)
rng = np.random.default_rng(2024)
u = rng.random((2, 3))
assert u.shape == (2, 3) and u.min() >= 0 and u.max() < 1
v = rng.integers(1, 7, size=100_000)
assert v.min() == 1 and v.max() == 6 and v.shape == (100_000,)  # high는 포함하지 않는다
assert rng.integers(1, 2, size=5, endpoint=True).max() == 2 and rng.integers(1, 2, size=5).max() == 1  # endpoint=True면 포함
assert set(np.unique(v).tolist()) == {1, 2, 3, 4, 5, 6}
assert abs(v.mean() - 3.5) < 0.05
assert np.all(np.abs(np.unique(v, return_counts=True)[1] - 100_000 / 6) < 1_500)
assert abs(rng.normal(10, 2, size=100_000).mean() - 10) < 0.1
x, y = rng.random((2, 100_000))
pi_est = 4 * np.mean(x**2 + y**2 < 1)
assert abs(pi_est - np.pi) < 0.05   # 허용 오차로만 확인한다(Q5)
dice = rng.integers(1, 7, size=(60_000, 2)).sum(axis=1)
assert abs(np.mean(dice == 7) - 1 / 6) < 0.02

A = np.array([[1, 2], [3, 4]])
assert (A * A).tolist() == [[1, 4], [9, 16]] and (A @ A).tolist() == [[7, 10], [15, 22]]  # 예측 문제
assert (A @ A)[0, 0] == 7 and (A * A)[0, 0] == 1
p, q = np.ones((3, 2), dtype=int), np.ones((2, 4), dtype=int)
assert (p @ q).shape == (3, 4) and np.array_equal(p @ q, np.matmul(p, q))  # Q3
for left, right in ((p, p), (q, p), (np.ones((2, 3)), np.ones((2, 2)))):
    try:
        left @ right
        raise SystemExit("안쪽 길이가 다르면 ValueError여야 한다")
    except ValueError:
        pass
assert (p @ p.T).shape == (3, 3) and (p.T @ p).shape == (2, 2)  # 전치로 안쪽을 맞춘다
B = np.array([[0, 1], [1, 0]])
assert not np.array_equal(A @ B, B @ A)                 # 순서를 바꾸면 결과가 다르다
for i in range(2):
    for j in range(2):
        assert (A @ B)[i, j] == (A[i, :] * B[:, j]).sum()  # 원소는 행과 열의 곱의 합
w = np.array([1, 2, 3])
M = np.arange(6).reshape(2, 3)
assert w @ w == 14 and (M @ w).shape == (2,) and (w @ M.T).shape == (2,)  # 1차원 규칙
assert np.array_equal(M @ w, np.dot(M, w)) and np.array_equal(A @ B, np.dot(A, B)) and w @ w == np.dot(w, w)
d3 = np.ones((2, 3, 4)) @ np.ones((2, 4, 5))
assert d3.shape == (2, 3, 5) and np.dot(np.ones((2, 3, 4)), np.ones((2, 4, 5))).shape == (2, 3, 2, 5)  # 3차원이 끼면 달라질 수 있다
assert np.dot(np.ones((2, 3, 4)), np.ones((4, 5))).shape == (np.ones((2, 3, 4)) @ np.ones((4, 5))).shape == (2, 3, 5)  # 같은 경우도 있다
assert np.array_equal(w @ M.T, np.dot(w, M.T)) and (w @ M.T).shape == (2,)  # (n,) @ (n, k)는 (k,)
assert M.T.shape == (3, 2) and w.T.shape == (3,) and np.shares_memory(M, M.T)  # 1차원의 .T는 그대로, 뷰
assert np.array_equal((A @ B).T, B.T @ A.T)

b = np.array([3, 5])
S = np.array([[2, 1], [1, 3]])
sol = np.linalg.solve(S, b)
assert sol.dtype == np.float64 and sol.shape == (2,) and np.allclose(sol, [0.8, 1.4])  # 정수 입력, 실수 결과
assert np.allclose(S @ sol, b)
assert np.linalg.solve(S, np.array([[3, 1], [5, 0]])).shape == (2, 2)  # b가 (n, k)이면 해도 (n, k)
c2 = np.linalg.solve(np.array([[1, 2], [3, -1]]), np.array([5, 1]))
assert np.allclose(c2, [1, 2])
for bad_a, bad_b in ((np.array([[1, 2], [2, 4]]), b), (np.ones((2, 3)), b)):
    try:
        np.linalg.solve(bad_a, bad_b)
        raise SystemExit("특이하거나 정방이 아니면 LinAlgError여야 한다")  # Q4
    except np.linalg.LinAlgError as e:
        assert isinstance(e, ValueError)                # LinAlgError는 ValueError의 하위 종류
price = np.array([3, 5, 2])
qty = np.array([[2, 0, 1], [1, 3, 0]])
assert (qty @ price).tolist() == [8, 18] and (price @ qty.T).tolist() == [8, 18]  # 실습
try:
    price @ qty
    raise SystemExit("(3,) @ (2, 3)은 ValueError여야 한다")
except ValueError:
    pass
print("quiz ok")
