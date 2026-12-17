import numpy as np

N = np.array([[5, 2], [2, 2]])
Z = np.array([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [1.0, 0.0, 1.0]])

tr, det = N[0, 0] + N[1, 1], N[0, 0] * N[1, 1] - N[0, 1] * N[1, 0]
hand = [float((tr + s * np.sqrt(tr * tr - 4 * det)) / 2) for s in (1, -1)]  # 6, 1
vals, vecs = np.linalg.eig(N)
assert np.abs(vals.imag).max() < 1e-12  # 복소수 dtype일 수 있어 허수부를 확인한다
print(hand, np.allclose(hand, np.sort(vals.real)[::-1]))  # 반환 순서가 정해져 있지 않아 정렬해 비교한다

for i in range(2):
    v = vecs[:, i].real
    assert np.allclose(N @ v, vals[i].real * v)  # 부호와 순서에 상관없이 성립하는 정의 Nv = λv
print("고유쌍 확인")

S = np.linalg.svd(Z)[1]
print(np.linalg.matrix_rank(Z), int((S > 1e-10).sum()))  # 랭크 = 0이 아닌 특이값의 수(허용 오차 1e-10)

print(sorted(round(float(z.imag), 3) for z in np.linalg.eigvals(np.array([[0, -1], [1, 0]]))))
