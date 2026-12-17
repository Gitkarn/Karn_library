# 경사하강법 (뼈대): TODO 부분을 채우세요.
import numpy as np

def q(x):
    return 4 * (x - 1) * (x - 1)  # 최솟값 0은 x = 1

def central(f, x, h):
    return (f(x + h) - f(x - h)) / (2 * h)

def descend(grad, x, lr, max_iter, tol):  # 기울기 크기가 tol 미만이거나 max_iter번 갱신하면 멈춘다 (완성된 함수)
    for k in range(max_iter):
        g = grad(x)
        if float(np.sqrt((g * g).sum())) < tol:
            return x, k, True
        x = x - lr * g
    return x, max_iter, False

def losses(grad, x, lr, steps):  # 처음 손실과 갱신마다의 손실 q(x)를 담은 목록을 돌려준다
    out = [q(x)]
    # TODO 2: steps번 x = x - lr * grad(x)로 갱신하고 갱신할 때마다 q(x)를 out에 추가하세요.
    return out

# TODO 1: 해석적 도함수 dq(x) = 8 * (x - 1)을 정의하고 x가 -1.0, 0.0, 2.5일 때 central(q, x, 1e-5)와
#         허용 오차 1e-6 안에서 같은지 assert로 검사한 뒤 "검사 통과"를 출력하세요.
# TODO 3: lr이 0.1, 0.25, 0.3일 때 x = 3.0에서 5번 갱신한 손실 목록을 소수 둘째 자리로 반올림해 찍고,
#         매 단계 줄었으면 "감소", 아니면 "감소하지 않음"을 함께 찍으세요.
# 도전: w(x) = x^4 - 3x^2 + x(도함수 4x^3 - 6x + 1)를 lr = 0.01, max_iter = 5000, tol = 1e-8로 descend해
#       시작점 0.5와 -0.1이 각각 어느 점에 도착하는지 소수 셋째 자리까지 찍으세요.
print(q(1.0), central(q, 0.0, 1e-5) < 0)
