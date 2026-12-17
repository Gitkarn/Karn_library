# 선형대수 요약: 2×2 행렬식·역행렬과 solve, 고유값·고유벡터(손계산과 eig), SVD와 랭크
import numpy as np

def det2(m):  # 2×2 행렬식 ad - bc
    return m[0, 0] * m[1, 1] - m[0, 1] * m[1, 0]

A = np.array([[2, 1], [1, 3]])
d = det2(A)  # 정수 계산이라 정확하게 5
inv = np.array([[A[1, 1], -A[0, 1]], [-A[1, 0], A[0, 0]]]) / d  # d != 0일 때만 쓸 수 있는 2×2 역행렬 공식
b = np.array([3.0, 5.0])
x = np.linalg.solve(A, b)  # 해만 필요하면 inv(A) @ b 대신 solve (5강)
print(d, np.allclose(A @ inv, np.eye(2)), [round(float(c), 3) for c in x], np.allclose(A @ x, b))
F = np.array([[0.1, 0.3], [0.7, 2.1]])  # 십진수로 읽으면 열이 비례해 det = 0이지만 저장된 근사값의 det는 0이 아니다
print(det2(F) == 0, abs(det2(F)) < 1e-12, np.linalg.matrix_rank(F))  # 저장된 값의 정확한 det는 0이 아니라 정확한 랭크는 2이고 1은 기본 허용 오차의 수치 랭크다

M = np.array([[4, 1], [2, 3]])
tr, dt = M[0, 0] + M[1, 1], det2(M)  # λ² - tr·λ + det = 0 의 해가 고유값
print([float((tr + s * np.sqrt(tr * tr - 4 * dt)) / 2) for s in (1, -1)])
hand = {5: np.array([1, 1]), 2: np.array([1, -2])}  # (M - λI)v = 0 을 손으로 푼 고유벡터
assert all(np.array_equal(M @ v, k * v) for k, v in hand.items())
vals, vecs = np.linalg.eig(M)  # 고유값 순서와 고유벡터의 부호는 보장되지 않는다(열은 길이 1)
order = np.argsort(-vals.real)  # 그래서 정렬하고 첫 성분이 1이 되게 맞춰 비교한다
assert np.abs(vals.imag).max() < 1e-12  # 반환이 복소수 dtype일 수 있어 허수부를 확인한 뒤 .real을 쓴다
for i in order:
    v = vecs[:, i].real
    print(round(float(vals[i].real), 3), [round(float(c), 3) for c in v / v[0]], np.allclose(M @ v, vals[i].real * v))
R = np.array([[0, -1], [1, 0]])  # 반시계 방향 90° 회전
print(sorted(round(float(z.imag), 3) for z in np.linalg.eigvals(R)), np.abs(np.linalg.eigvals(R).real).max() < 1e-12)  # 고유값 ±i

B = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
U, S, Vt = np.linalg.svd(B)  # 기본 full_matrices=True
print(U.shape, S.shape, Vt.shape, [round(float(s), 3) for s in S])  # 특이값은 0 이상이고 큰 것부터
U2, S2, Vt2 = np.linalg.svd(B, full_matrices=False)
print(U2.shape, np.allclose((U2 * S2) @ Vt2, B), np.allclose((U[:, :2] * S) @ Vt, B))  # U·diag(S)·Vᵀ 복원
C = np.outer([1.0, 2.0, 3.0], [1.0, 2.0])  # 열이 비례하는 3×2
print(np.linalg.matrix_rank(B), np.linalg.matrix_rank(C), np.linalg.svd(C)[1][1] < 1e-12)  # 랭크 = 0이 아닌 특이값의 수
