import numpy as np

def f(x):
    return x * x * x - 3 * x

def w(x, y):
    return x * y * y

def central(func, x, h):
    return (func(x + h) - func(x - h)) / (2 * h)

def df(x):
    return 3 * x * x - 3

for x in (-2.0, 0.0, 1.5):
    assert abs(central(f, x, 1e-5) - df(x)) < 1e-6  # 허용 오차 안에서 같다
print("검사 통과")

for x0 in (1.0, -1.0):  # df(x0) = 0인 점
    around = (f(x0 - 0.1), f(x0), f(x0 + 0.1))
    mid = around[1]  # ±0.1의 값과 비교한 결과일 뿐 증명은 아니다
    print(x0, "극솟값" if mid < min(around[0], around[2]) else "극댓값" if mid > max(around[0], around[2]) else "극값 아님")

grad = np.array([central(lambda t: w(t, 3.0), 2.0, 1e-5), central(lambda t: w(2.0, t), 3.0, 1e-5)])
print([round(float(c), 3) for c in grad], np.allclose(grad, [9, 12], atol=1e-6))

errs = {h: abs(central(f, 2.0, h) - df(2.0)) for h in (1e-3, 1e-6, 1e-12)}
print(f"{min(errs, key=errs.get):.0e}")  # 너무 크면 절단 오차, 너무 작으면 반올림 오차
