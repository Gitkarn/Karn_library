# 벡터의 노름과 내적, 행렬 곱을 순수 파이썬 손계산과 NumPy로 대조한다
import numpy as np

a = np.array([3, 4])
b = np.array([4, -3])
print(a + b, 2 * a)  # 같은 길이면 성분별 덧셈, 스칼라배는 모든 성분에 곱한다
print(np.linalg.norm(a), np.linalg.norm(a, ord=1))  # 1차원 배열: 기본은 L2 √(9+16)=5, ord=1이면 L1 3+4=7

hand = sum(x * y for x, y in zip([3, 4], [4, -3]))  # 손계산: 대응 성분의 곱의 합
print(hand, a @ b, (a * b).sum(), np.dot(a, b))  # 네 방법 모두 0: 영벡터가 아닌 두 벡터의 내적이 0이면 직교
print(np.linalg.norm(a + b) < np.linalg.norm(a) + np.linalg.norm(b))  # 삼각부등식: 이 예에서는 √50 < 10

u, v = np.array([1, 0]), np.array([1, 1])  # 둘 다 영벡터가 아니라서 각도가 정의된다
cos = u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
print(round(float(cos), 3), round(float(np.degrees(np.arccos(np.clip(cos, -1, 1)))), 1))  # 0.707 45.0, 반올림으로 1을 넘는 값은 clip

A = np.array([[1, 2], [3, 4]])
x = np.array([5, 6])
rows = [sum(r * c for r, c in zip(row, [5, 6])) for row in [[1, 2], [3, 4]]]  # 손계산: 행마다 x와 내적
print(rows, A @ x, 5 * A[:, 0] + 6 * A[:, 1])  # 행마다 내적 = 열의 가중합

def matmul_hand(P, Q):  # (i, j) 원소 = P의 i행과 Q의 j열의 곱의 합
    return [[sum(P[i][k] * Q[k][j] for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]

B = np.array([[0, 1], [1, 0]])  # 오른쪽에 곱하면 두 열을 맞바꾼다
print(A @ B, B @ A)  # 같은 모양의 정방행렬인 이 예에서는 AB와 BA가 다르다
print(matmul_hand(A.tolist(), B.tolist()) == (A @ B).tolist())  # 이 예의 작은 정수에서는 손계산과 NumPy가 정확히 같다
print(A * B)  # *는 행렬 곱이 아니라 요소별 곱
print(np.array([[0, -1], [1, 0]]) @ np.array([1, 0]))  # 이 행렬은 (1, 0)을 (0, 1)로 보낸다: 반시계 90도 회전
try:
    np.ones((2, 3)) @ np.ones((2, 3))  # 안쪽 3과 2가 다르다
except ValueError as e:
    print(type(e).__name__)
