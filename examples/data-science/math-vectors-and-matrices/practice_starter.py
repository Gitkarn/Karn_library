# 벡터와 행렬 (뼈대): TODO 부분을 채우세요.
import numpy as np

p = np.array([1, 2, 2])
q = np.array([2, 0, -1])
prices = np.array([[3, 5], [4, 2]])  # 행은 가게 2곳, 열은 상품 2종의 가격
qty = np.array([2, 3])  # 상품별 수량
M = np.array([[1, 1], [0, 1]])
N = np.array([[1, 0], [1, 1]])

# TODO 1: p와 q의 L2 노름과 내적을 출력하세요. 내적이 0이면 "직교", 아니면 "직교 아님"도 출력합니다.
# TODO 2: prices @ qty로 가게별 총액을 구해 출력하세요. 첫 가게의 총액을 np.dot과 행 하나로도 구해 같은지 확인합니다.
# TODO 3: M @ N과 N @ M을 출력하고 같은지 np.array_equal로 확인하세요.
# 도전: 영벡터 z = np.array([0, 0, 0])와 p의 코사인 값을 구하되, 노름이 0이면 "정의되지 않음"을 출력하세요.
print(p.shape, q.shape, prices.shape, qty.shape, M.shape, N.shape)
