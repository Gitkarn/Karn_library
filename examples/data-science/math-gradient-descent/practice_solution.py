import numpy as np

def q(x):
    return 4 * (x - 1) * (x - 1)

def central(f, x, h):
    return (f(x + h) - f(x - h)) / (2 * h)

def descend(grad, x, lr, max_iter, tol):
    for k in range(max_iter):
        g = grad(x)
        if float(np.sqrt((g * g).sum())) < tol:
            return x, k, True
        x = x - lr * g
    return x, max_iter, False

def dq(x):
    return 8 * (x - 1)

def losses(grad, x, lr, steps):
    out = [q(x)]
    for _ in range(steps):
        x = x - lr * grad(x)
        out.append(q(x))
    return out

for x in (-1.0, 0.0, 2.5):
    assert abs(central(q, x, 1e-5) - dq(x)) < 1e-6  # 허용 오차 안에서 같다
print("검사 통과")

for lr in (0.1, 0.25, 0.3):  # 이 q에서는 x - 1이 (1 - 8·lr)배가 된다
    ls = losses(dq, 3.0, lr, 5)
    print(lr, [round(v, 2) for v in ls], "감소" if all(a > b for a, b in zip(ls, ls[1:])) else "감소하지 않음")

for x0 in (0.5, -0.1):  # 이 w, lr, 시작점에서 도착하는 점
    x, k, ok = descend(lambda p: 4 * p * p * p - 6 * p + 1, np.array([x0]), 0.01, 5000, 1e-8)
    print(x0, f"{float(x[0]):.3f}", ok)
