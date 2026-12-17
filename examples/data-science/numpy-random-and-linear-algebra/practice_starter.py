# 시뮬레이션과 행렬 (뼈대): TODO 부분을 채우세요.
import numpy as np

rng = np.random.default_rng(123)  # 시드를 고정한다
n = 60_000
qty = np.array([[2, 0, 1], [1, 3, 0]])  # 행은 손님 2명, 열은 상품 3종의 수량
price = np.array([3, 5, 2])  # 상품별 가격
coef = np.array([[1, 2], [3, -1]])  # x + 2y = 5, 3x - y = 1
rhs = np.array([5, 1])

# TODO 1: 주사위 두 개를 n번 던져(rng.integers(1, 7, size=(n, 2))) 합이 7인 비율을 구하고,
#         이론값 1/6과의 차이가 0.02 미만인지 출력하세요. 난수 값 자체는 출력하지 않습니다.
# TODO 2: qty @ price로 손님별 총액을 구해 출력하세요. 결과의 shape도 출력하세요.
# TODO 3: np.linalg.solve로 coef x = rhs를 풀고, 해와 np.allclose(coef @ 해, rhs)를 출력하세요.
# 도전: price @ qty는 왜 오류인지 shape로 설명하고, 같은 값을 구하는 price @ qty.T를 출력하세요.
print(n, qty.shape, price.shape, coef.shape, rhs.shape, rng.random(1).shape)
