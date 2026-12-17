# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 작은 값의 기본 정수 입력은 ==, 실수는 allclose로 비교한다(고정폭 정수는 넘칠 수 있어 반례를 따로 단언한다). 경고(RuntimeWarning)를 일으키는 영벡터 나눗셈은 노름이 0인지 먼저 검사한다.
import itertools

import numpy as np

a, b = np.array([1, 2]), np.array([3, 4])
assert (a * b).tolist() == [3, 8] and a @ b == 11  # 예측 문제: 요소별 곱 벡터와 내적 하나

# 이론 1: 덧셈·스칼라배·노름
assert (a + b).tolist() == [4, 6] and (3 * a).tolist() == [3, 6]
v, w = np.array([3, 4]), np.array([4, -3])
assert np.linalg.norm(v) == 5.0 and np.linalg.norm(v, ord=1) == 7.0 and np.linalg.norm(w) == 5.0
assert np.linalg.norm(np.array([-6, 8])) == 10.0 and np.linalg.norm(np.array([-6, 8]), ord=1) == 14.0  # Q3
assert np.isclose(np.linalg.norm(v), np.sqrt((v**2).sum())) and np.linalg.norm(v, ord=1) == np.abs(v).sum()  # 1차원 기본은 L2
for c in (-2, 0, 3, 0.5):
    for o in (None, 1):
        assert np.isclose(np.linalg.norm(c * v, ord=o), abs(c) * np.linalg.norm(v, ord=o))  # ‖c·v‖ = |c|·‖v‖
for o in (None, 1):  # 노름은 0 이상이고 0이 되는 것은 영벡터뿐(작은 정수 벡터 전수 확인)
    for t in itertools.product(range(-2, 3), repeat=3):
        n = np.linalg.norm(np.array(t), ord=o)
        assert n >= 0 and (n == 0) == (t == (0, 0, 0))
M2 = np.array([[1, 2], [3, 4]])
assert np.isclose(np.linalg.norm(M2), np.linalg.norm(M2.ravel())) and np.isclose(np.linalg.norm(M2), np.sqrt(30))  # 2차원 기본: 펼친 노름
assert not np.isclose(np.linalg.norm(M2), np.linalg.norm(M2[0]))  # 한 행의 L2 노름이 아니다
assert np.linalg.norm(v + w) < np.linalg.norm(v) + np.linalg.norm(w) and np.isclose(np.linalg.norm(v + w), np.sqrt(50))  # 엄격한 부등
assert np.isclose(np.linalg.norm(v + 2 * v), np.linalg.norm(v) + np.linalg.norm(2 * v))  # 같은 방향이면 L2에서 등호
rng = np.random.default_rng(0)
for x, y in rng.integers(-9, 10, size=(200, 2, 4)):
    for o in (None, 1):
        assert np.linalg.norm(x + y, ord=o) <= np.linalg.norm(x, ord=o) + np.linalg.norm(y, ord=o) + 1e-9  # 삼각부등식(허용 오차)
assert np.linalg.norm(np.array([1, 1]) + np.array([1, 0]), ord=1) == 3 == 2 + 1  # L1은 모든 성분에서 aᵢbᵢ ≥ 0이면 방향이 달라도 등호
assert not np.isclose(np.linalg.norm(np.array([1, 1]) + np.array([1, 0])), np.sqrt(2) + 1)  # 같은 쌍이 L2에서는 등호가 아니다

# 이론 2: 내적과 각도
assert v @ w == 0 and (v * w).sum() == 0 and np.dot(v, w) == 0 and a @ b == b @ a  # 직교 예와 교환
try:
    np.array([1, 2, 3]) @ np.array([1, 2])
    raise SystemExit("길이가 다르면 ValueError여야 한다")
except ValueError:
    pass
assert np.dot(3, a).tolist() == [3, 6] and (3 * a).tolist() == [3, 6]  # np.dot은 스칼라도 받는다
try:
    3 @ a
    raise SystemExit("스칼라 @ 벡터는 ValueError여야 한다")
except ValueError:
    pass
def cos(x, y):  # 영벡터가 아닐 때만 정의된다
    n = np.linalg.norm(x) * np.linalg.norm(y)
    assert n != 0
    return x @ y / n
u, s = np.array([1, 0]), np.array([1, 1])
assert np.isclose(cos(u, s), np.sqrt(0.5)) and np.isclose(np.degrees(np.arccos(cos(u, s))), 45)
assert np.isclose(cos(v, 2 * v), 1) and np.isclose(cos(v, -v), -1) and np.isclose(cos(v, w), 0)
assert np.isclose(np.degrees(np.arccos(cos(v, w))), 90)  # 영벡터가 아닌 두 벡터의 내적이 0이면 90도
assert 10 * u @ s == 10 and u @ s == 1 and np.isclose(cos(10 * u, s), cos(u, s))  # 이 예에서 내적은 크기에 비례해 커지지만 코사인은 그대로다
for x, y in rng.integers(-5, 6, size=(300, 2, 3)):
    if np.linalg.norm(x) and np.linalg.norm(y):
        assert -1 - 1e-12 <= cos(x, y) <= 1 + 1e-12
one = np.array([1, 1, 1])
over = cos(one, 2 * one)
assert over > 1 and over - 1 < 1e-12 and np.clip(over, -1, 1) == 1.0  # 반올림으로 1을 조금 넘는 값이 나올 수 있어 arccos 앞에서 clip
assert np.degrees(np.arccos(np.clip(over, -1, 1))) == 0.0
z = np.zeros(2, dtype=int)
assert z @ v == 0 and z @ w == 0 and z @ z == 0 and np.linalg.norm(z) == 0  # 영벡터와의 내적은 0, 노름도 0
p, q = np.array([1, 2, 2]), np.array([2, 0, -1])
assert p @ q == 0 and np.linalg.norm(p) == 3.0 and np.isclose(np.linalg.norm(q), np.sqrt(5))  # 실습

# 이론 3: 행렬×벡터, 선형 변환
A = np.array([[1, 2], [3, 4]])
x = np.array([5, 6])
assert (A @ x).tolist() == [17, 39] and (A @ x).shape == (2,)
assert (A @ x).tolist() == [A[i] @ x for i in range(2)] == (5 * A[:, 0] + 6 * A[:, 1]).tolist()  # 행마다 내적 = 열의 가중합
T = np.arange(6).reshape(2, 3)
assert (T @ np.array([1, 2, 3])).shape == (2,) and (T @ np.array([1, 2, 3])).tolist() == [8, 26]
y = np.array([-1, 2])
assert (A @ (x + y)).tolist() == (A @ x + A @ y).tolist() and (A @ (3 * x)).tolist() == (3 * (A @ x)).tolist()  # 선형성(이 예의 작은 정수에서는 정확)
Af, xf, yf = rng.random((2, 2)), rng.random(2), rng.random(2)
assert np.allclose(Af @ (xf + yf), Af @ xf + Af @ yf) and np.allclose(Af @ (0.3 * xf), 0.3 * (Af @ xf))  # 실수는 allclose
R = np.array([[0, -1], [1, 0]])
assert (R @ np.array([1, 0])).tolist() == [0, 1] and (R @ np.array([2, 3])).tolist() == [-3, 2]  # Q5
assert (R @ np.array([2, 3])).tolist() == (2 * R[:, 0] + 3 * R[:, 1]).tolist()
assert np.isclose(np.linalg.norm(R @ np.array([2, 3])), np.linalg.norm(np.array([2, 3])))  # 이 예에서 90도 회전은 크기를 바꾸지 않는다

def matmul_hand(P, Q):
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]
for shp in (((2, 2), (2, 2)), ((2, 3), (3, 2)), ((3, 2), (2, 4)), ((1, 3), (3, 1))):
    P, Q = rng.integers(-3, 4, size=shp[0]), rng.integers(-3, 4, size=shp[1])
    assert (P @ Q).shape == (shp[0][0], shp[1][1]) and matmul_hand(P.tolist(), Q.tolist()) == (P @ Q).tolist()  # 손계산 = NumPy
    assert np.array_equal(P @ Q, np.dot(P, Q))
assert (np.ones((4, 3), dtype=int) @ np.ones(3, dtype=int)).shape == (4,)  # Q1
try:
    np.ones(3, dtype=int) @ np.ones((4, 3), dtype=int)
    raise SystemExit("(3,) @ (4, 3)은 ValueError여야 한다")
except ValueError:
    pass
try:
    np.ones((2, 3)) @ np.ones((2, 3))
    raise SystemExit("안쪽 길이가 다르면 ValueError여야 한다")
except ValueError:
    pass

# 교환법칙: 일반적으로 성립하지 않는다
B = np.array([[0, 1], [1, 0]])
assert (A @ B).tolist() == [[2, 1], [4, 3]] and (B @ A).tolist() == [[3, 4], [1, 2]] and not np.array_equal(A @ B, B @ A)  # Q4
assert (A * B).tolist() == [[0, 2], [3, 0]] and not np.array_equal(A * B, A @ B)  # *는 요소별
assert (np.ones((2, 3)) @ np.ones((3, 2))).shape == (2, 2) and (np.ones((3, 2)) @ np.ones((2, 3))).shape == (3, 3)  # 모양부터 다르다
assert (T @ np.array([1, 2, 3])).shape == (2,)  # (2, 3) @ (3,)는 정의되지만 반대 순서는 아래처럼 오류
try:
    np.array([1, 2, 3]) @ T
    raise SystemExit("(3,) @ (2, 3)은 ValueError여야 한다")
except ValueError:
    pass
I = np.eye(2, dtype=int)
D1, D2 = np.diag([2, 3]), np.diag([5, 7])
R2 = np.array([[-1, 0], [0, -1]])  # 180도 회전
for X, Y in ((A, I), (A, A), (D1, D2), (R, R2), (A, 3 * I)):
    assert np.array_equal(X @ Y, Y @ X)  # 성립하는 특수한 경우
mats = [np.array(t).reshape(2, 2) for t in itertools.product((0, 1), repeat=4)]  # 원소가 0 또는 1인 2x2 행렬 16개
same = sum(np.array_equal(X @ Y, Y @ X) for X in mats for Y in mats)
assert 0 < same < len(mats) ** 2  # 가환인 쌍도 아닌 쌍도 있다
C = np.array([[2, 0], [1, 1]])
assert np.array_equal((A @ B) @ C, A @ (B @ C))  # 결합법칙(이 예의 작은 정수에서는 정확)
f1, f2, f3 = np.array([[0.1]]), np.array([[0.2]]), np.array([[0.3]])
assert ((f1 @ f2) @ f3).item() != (f1 @ (f2 @ f3)).item() and np.allclose((f1 @ f2) @ f3, f1 @ (f2 @ f3))  # 실수는 반올림 차이
assert np.array_equal(A @ (B @ x), (A @ B) @ x) and not np.array_equal(A @ (B @ x), B @ (A @ x))  # 합성은 순서가 중요

# 고정폭 정수는 넘칠 수 있다: 수학적 항등식과 배열 계산은 다르다
i8 = np.array([8, 8], dtype=np.int8)
assert i8 @ i8 == -128 and (i8 * i8).sum() == 128 and (i8 * i8).sum().dtype.kind == 'i'  # @는 int8로 넘치고 sum은 승격된다
j8 = np.array([16, 0], dtype=np.int8)
assert j8 @ j8 == 0 and int(j8[0]) ** 2 == 256  # 넘친 0을 직교·영벡터 판정에 쓰면 안 된다
assert np.linalg.norm(j8) == 16.0 and (j8 @ j8) / (np.linalg.norm(j8) * np.linalg.norm(j8)) == 0.0  # 배열 계산 코사인 0: 같은 두 벡터가 직교(90도)로 보인다
assert int(j8[0]) ** 2 / (16.0 * 16.0) == 1.0  # 정확한 내적 256이면 코사인 1, 각 0도
i1, i2, i3 = np.array([[100]], dtype=np.int8), np.array([[2]], dtype=np.int8), np.array([[1]], dtype=np.int16)
assert ((i1 @ i2) @ i3).item() == -56 and (i1 @ (i2 @ i3)).item() == 200  # 결합법칙이 배열 계산에서는 어긋난다

# 퀴즈 2: 영벡터와의 각도는 정의되지 않는다
assert z @ v == 0 and np.linalg.norm(z) * np.linalg.norm(v) == 0
print("quiz ok")
