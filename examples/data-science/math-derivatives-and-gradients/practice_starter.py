# 미분과 기울기 벡터 (뼈대): TODO 부분을 채우세요.
import numpy as np

def f(x):
    return x * x * x - 3 * x  # 해석적 도함수는 3x^2 - 3

def w(x, y):
    return x * y * y  # 편미분은 y^2 (y를 고정), 2xy (x를 고정)

def central(func, x, h):
    return (func(x + h) - func(x - h)) / (2 * h)

# TODO 1: 해석적 도함수 df(x) = 3x^2 - 3을 정의하고 x가 -2.0, 0.0, 1.5일 때 central(f, x, 1e-5)와
#         허용 오차 1e-6 안에서 같은지 assert로 검사한 뒤 "검사 통과"를 출력하세요.
# TODO 2: df(x) = 0인 x = 1.0 과 x = -1.0 에서 f(x - 0.1), f(x), f(x + 0.1)을 비교해
#         가운데 값이 두 값보다 모두 작으면 "극솟값", 모두 크면 "극댓값", 아니면 "극값 아님"을 출력하세요.
# TODO 3: w의 (2.0, 3.0)에서 기울기 벡터를 중심차분으로 구해(다른 변수는 고정) 해석적인 값 (9, 12)와 np.allclose로 비교해 출력하세요.
# 도전: x = 2.0에서 h가 1e-3, 1e-6, 1e-12일 때 central(f, 2.0, h)와 df(2.0) = 9의 오차를 구해 오차가 가장 작은 h를 출력하세요.
print(f(1.0), w(1.0, 1.0), central(f, 0.0, 1e-5) < 0)
