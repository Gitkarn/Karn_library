# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 고유값·SVD 결과는 BLAS에 따라 부호·순서·끝자리가 달라질 수 있어 정의(A v = λ v, 복원)와 허용 오차로만 확인하고, 정수로 정해지는 값만 ==로 비교한다.
import itertools
from fractions import Fraction
import numpy as np

def det2(m):
    return m[0, 0] * m[1, 1] - m[0, 1] * m[1, 0]

rng = np.random.default_rng(0)  # 난수 값은 찍지 않고 성질만 확인한다

# 이론 1: 2×2 행렬식과 역행렬
for a, b, c, d in itertools.product(range(-3, 4), repeat=4):  # 성분이 -3..3인 정수 2×2 행렬 2401개 전수
    m = np.array([[a, b], [c, d]], dtype=float)
    assert abs(det2(m) - np.linalg.det(m)) < 1e-9  # 손 공식과 라이브러리 값(허용 오차)
    assert (det2(m) != 0) == (np.linalg.matrix_rank(m) == 2)  # 성분이 -3..3인 이 행렬들에서는 det가 0이 아닌 것과 랭크 2가 같다
    if det2(m) != 0:
        assert np.allclose(m @ (np.array([[d, -b], [-c, a]]) / det2(m)), np.eye(2))  # 2×2 역행렬 공식
A = np.array([[2, 1], [1, 3]])
assert det2(A) == 5 and np.allclose(np.linalg.solve(A, [3.0, 5.0]), [0.8, 1.4])
S1 = np.array([[1.0, 2.0], [2.0, 4.0]])
assert det2(S1) == 0 and np.linalg.matrix_rank(S1) == 1  # Q3
try:
    np.linalg.inv(S1)
    raise AssertionError("이 정수 특이행렬은 LU의 피벗이 정확히 0이라 오류가 난다")
except np.linalg.LinAlgError:
    pass
F = np.array([[0.1, 0.3], [0.7, 2.1]])  # 십진수로 읽으면 둘째 열이 첫째 열의 3배라 det = 0이지만, 배열에는 binary64 근사가 저장된다
assert det2(F) != 0 and 1e-17 < abs(det2(F)) < 1e-16 and np.linalg.matrix_rank(F) == 1  # float det도 0이 아니다. matrix_rank 1은 허용 오차 기준의 수치적 판단이다
fr = [[Fraction(float(v)) for v in row] for row in F]  # 저장된 값을 유리수로 바꾼 정확한 행렬식도 0이 아니다
assert fr[0][0] * fr[1][1] - fr[0][1] * fr[1][0] == Fraction(3, 2 ** 56)
assert np.linalg.matrix_rank(F, tol=0) == 2  # 허용 오차 0으로 보면 정확한 랭크 2와 같다(기본 허용 오차의 수치 랭크는 1)
assert np.linalg.matrix_rank(np.diag([1.0, 1e-16])) == 1 and np.linalg.det(np.diag([1.0, 1e-16])) != 0  # 가역인 대각행렬도 기본 허용 오차에서 랭크 1
small = 1e-10 * np.eye(2)  # det = 1e-20이지만 역행렬이 있다: det의 크기만으로 특이 여부를 판정할 수 없다
assert abs(det2(small) - 1e-20) < 1e-30 and np.allclose(np.linalg.inv(small) @ small, np.eye(2)) and np.linalg.matrix_rank(small) == 2
for _ in range(50):  # solve와 inv(A) @ b는 같은 해를 준다(허용 오차 안에서). 어느 쪽 오차가 작은지는 경향일 뿐 단정하지 않는다
    m, b = rng.standard_normal((4, 4)), rng.standard_normal(4)
    assert np.allclose(np.linalg.solve(m, b), np.linalg.inv(m) @ b, atol=1e-8)

# 이론 2: 고유값과 고유벡터
M = np.array([[4, 1], [2, 3]])
assert M[0, 0] + M[1, 1] == 7 and det2(M) == 10  # λ² - 7λ + 10 = 0 → 5, 2
for lam, v in ((5, np.array([1, 1])), (2, np.array([1, -2]))):
    assert np.array_equal(M @ v, lam * v) and np.array_equal(M @ (3 * v), lam * (3 * v)) and np.array_equal(M @ (-v), lam * (-v))  # 0이 아닌 스칼라배도 고유벡터(0배는 M v = λ v를 만족해도 영벡터라 고유벡터가 아니다)
    assert np.array_equal(M @ (0 * v), lam * (0 * v)) and not (0 * v).any()
    assert np.array_equal((M - lam * np.eye(2, dtype=int)) @ v, [0, 0])  # (M - λI)v = 0
assert np.linalg.matrix_rank(M - 5 * np.eye(2)) == 1 and np.linalg.matrix_rank(M - 4 * np.eye(2)) == 2  # 5는 고유값, 4는 아니다
z = np.zeros(2)
assert np.array_equal(M @ z, 7 * z) and np.array_equal(M @ z, -3 * z)  # 영벡터는 어떤 λ에서도 성립해 고유벡터로 치지 않는다
vals, vecs = np.linalg.eig(M)
assert np.abs(vals.imag).max() < 1e-12 and np.allclose(np.sort(vals.real), [2, 5])
assert vals.dtype.kind == "c" and vecs.dtype.kind == "c"  # 이 고정 버전에서는 실수 행렬의 결과도 복소수 dtype이라 .real을 쓴다(다른 버전에서도 .real은 동작)
for i in range(2):
    v, lam = vecs[:, i].real, vals[i].real
    assert np.allclose(M @ v, lam * v) and abs(np.linalg.norm(v) - 1) < 1e-12  # 열은 길이 1, 정의를 만족
    h = np.array([1, 1] if abs(lam - 5) < 1e-9 else [1, -2])
    assert abs(v[0] * h[1] - v[1] * h[0]) < 1e-12  # 손으로 구한 벡터와 평행(부호·크기만 다를 수 있음)
assert np.allclose(vecs @ np.diag(vals) @ np.linalg.inv(vecs), M)  # 대각화 M = V diag(λ) V⁻¹
S2 = np.array([[2, 1], [1, 2]])  # Q1: v = (1, 1)에서 S2 @ v = 3v
assert np.array_equal(S2 @ np.array([1, 1]), 3 * np.array([1, 1])) and np.allclose(np.sort(np.linalg.eigvalsh(S2)), [1, 3])
Rm = np.array([[0, -1], [1, 0]])  # Q5: 90° 회전
ev = np.linalg.eigvals(Rm)
assert np.allclose(sorted(ev.imag), [-1, 1]) and np.abs(ev.real).max() < 1e-12
for vx, vy in itertools.product(range(-5, 6), repeat=2):  # 정수 벡터 121개: 영벡터가 아니면 Rm @ v와 평행하지 않다(외적 = vx² + vy²)
    if (vx, vy) != (0, 0):
        w = Rm @ np.array([vx, vy])
        assert vx * w[1] - vy * w[0] == vx * vx + vy * vy > 0
for _ in range(200):  # 이 예에서 확인한 실수 대칭 행렬 200개: 고유값의 허수부가 0이고 eigh는 오름차순 반환
    g = rng.integers(-5, 6, size=(3, 3))
    sm = g + g.T
    assert np.abs(np.linalg.eigvals(sm).imag).max() < 1e-8 and np.all(np.diff(np.linalg.eigh(sm)[0]) >= 0)
J = np.array([[1, 1], [0, 1]])  # 대각화할 수 없는 예: 고유값은 1 하나(tr = 2, det = 1)이고 독립인 고유벡터가 하나뿐
assert J[0, 0] + J[1, 1] == 2 and det2(J) == 1
for vx, vy in itertools.product(range(-5, 6), repeat=2):  # (J - I)v = (vy, 0)이 0이려면 vy = 0
    assert np.array_equal((J - np.eye(2, dtype=int)) @ np.array([vx, vy]), [0, 0]) == (vy == 0)
assert abs(np.linalg.det(np.linalg.eig(J)[1])) < 1e-10  # eig가 돌려준 두 열도 거의 평행하다

# 이론 3: SVD와 랭크
for shape in ((3, 2), (4, 4), (2, 5)):
    B = rng.standard_normal(shape)
    k = min(shape)
    U, S, Vt = np.linalg.svd(B)
    assert U.shape == (shape[0], shape[0]) and Vt.shape == (shape[1], shape[1]) and S.shape == (k,)  # full_matrices=True
    assert np.all(S >= 0) and np.all(np.diff(S) <= 0)  # 0 이상, 큰 것부터
    assert np.allclose((U[:, :k] * S) @ Vt[:k], B)
    if shape[0] > k:  # full U의 나머지 열(k번째 이후)에는 대응하는 Vt의 행이 없고 복원에도 쓰이지 않는다: 부호를 바꿔도 곱이 같다
        U4 = U.copy()
        U4[:, k:] *= -1
        assert np.allclose((U4[:, :k] * S) @ Vt[:k], B)
    U2, S2_, Vt2 = np.linalg.svd(B, full_matrices=False)
    assert U2.shape == (shape[0], k) and Vt2.shape == (k, shape[1]) and np.allclose((U2 * S2_) @ Vt2, B)
    assert np.allclose(U.T @ U, np.eye(shape[0])) and np.allclose(Vt @ Vt.T, np.eye(shape[1]))
    for j in range(k):  # U의 열 j와 Vt의 행 j의 부호를 함께 바꿔도 같은 곱: 부호는 정해져 있지 않다
        U3, V3 = U2.copy(), Vt2.copy()
        U3[:, j], V3[j] = -U3[:, j], -V3[j]
        assert np.allclose((U3 * S2_) @ V3, B)
    ev = np.sort(np.linalg.eigvalsh(B.T @ B))[::-1]  # 0이 아닌 특이값의 제곱 = BᵀB의 0이 아닌 고유값
    assert np.allclose(ev[:k], S2_ ** 2) and np.all(np.abs(ev[k:]) < 1e-9)
Sq = np.array([[1.0, 2.0], [3.0, 4.0]])  # 정사각형(m = n)이면 full U로도 U @ diag(S) @ Vt가 복원된다
Us, Ss, Vs = np.linalg.svd(Sq)
assert Us.shape == (2, 2) and np.allclose(Us @ np.diag(Ss) @ Vs, Sq)
B = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
U, S, Vt = np.linalg.svd(B)
try:
    U @ np.diag(S) @ Vt  # Q4: (3, 3) @ (2, 2)
    raise AssertionError("모양이 맞지 않아 ValueError가 나야 한다")
except ValueError:
    pass
assert [round(float(s), 3) for s in S] == [9.526, 0.514]
assert np.allclose(np.linalg.svd(np.array([[3.0, 0.0], [0.0, -2.0]]))[1], [3, 2])  # 음수 대각 성분이어도 특이값은 0 이상
C = np.outer([1.0, 2.0, 3.0], [1.0, 2.0])
assert np.linalg.matrix_rank(C) == 1 and np.linalg.svd(C)[1][1] < 1e-12  # 랭크 1: 두 번째 특이값은 반올림 수준
for m in (B, C, F, np.zeros((3, 2)), np.eye(4)):  # 랭크 = 허용 오차보다 큰 특이값의 수, 그리고 min(m, n) 이하
    s = np.linalg.svd(m, compute_uv=False)
    tol = s.max() * max(m.shape) * np.finfo(float).eps
    assert np.linalg.matrix_rank(m) == (s > tol).sum() <= min(m.shape)
Zr = np.array([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [1.0, 0.0, 1.0]])  # 직접 해 보기
assert np.linalg.matrix_rank(Zr) == 2 == int((np.linalg.svd(Zr)[1] > 1e-10).sum())
print("quiz ok")
