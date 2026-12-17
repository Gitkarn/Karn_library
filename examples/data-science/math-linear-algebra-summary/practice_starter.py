# 선형대수 요약 (뼈대): TODO 부분을 채우세요.
import numpy as np

N = np.array([[5, 2], [2, 2]])  # 대칭 행렬
Z = np.array([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0], [1.0, 0.0, 1.0]])  # 2행이 1행의 2배

# TODO 1: N의 대각합 tr과 행렬식 det(ad - bc)로 고유값 (tr ± √(tr² - 4det)) / 2를 큰 순서로 구하고,
#         np.linalg.eig(N)의 고유값을 큰 순서로 정렬해 np.allclose로 비교한 결과를 출력하세요.
# TODO 2: eig가 돌려준 각 고유벡터(열)와 고유값에 대해 N @ v가 λ * v와 np.allclose로 같은지 assert로 검사하고 "고유쌍 확인"을 출력하세요.
# TODO 3: Z의 랭크를 np.linalg.matrix_rank로 구하고, np.linalg.svd(Z)의 특이값 중 1e-10보다 큰 것의 개수와 같은지 비교해 둘 다 출력하세요.
# 도전: 회전 행렬 [[0, -1], [1, 0]]의 고유값의 허수부를 반올림해 오름차순으로 출력하세요.
print(N.shape, Z.shape, np.linalg.matrix_rank(N))
