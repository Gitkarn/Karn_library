# 경사하강법: 학습률 비교, 기울기 크기로 멈추기, 2변수 이차 손실, 시작점에 따라 달라지는 도착점, 작은 직선 맞추기
import numpy as np

def central(f, x, h):  # 15강의 중심차분
    return (f(x + h) - f(x - h)) / (2 * h)

def path(grad, x, lr, steps):  # x <- x - lr * grad(x)를 steps번 되풀이한 x의 기록
    xs = [x]
    for _ in range(steps):
        xs.append(xs[-1] - lr * grad(xs[-1]))
    return xs

def descend(grad, x, lr, max_iter, tol):  # 기울기 크기가 tol 미만이거나 max_iter번 갱신하면 멈춘다
    for k in range(max_iter):
        g = grad(x)
        if float(np.sqrt((g * g).sum())) < tol:  # 기울기의 노름(14강)을 곱셈과 덧셈만으로 구한다
            return x, k, True
        x = x - lr * g
    return x, max_iter, False

def f(x):  # 최솟값 0은 x = 3
    return (x - 3) * (x - 3)

def df(x):
    return 2 * (x - 3)

assert abs(central(f, 1.0, 1e-5) - df(1.0)) < 1e-6  # 쓰기 전에 15강처럼 도함수를 검사한다
for lr in (0.1, 0.9, 1.0, 1.1):  # 이 f에서는 x - 3이 (1 - 2·lr)배가 된다
    xs = path(df, 0.0, lr, 4)
    print(lr, [round(x, 2) for x in xs], [round(f(x), 2) for x in xs])
for lr in (0.1, 1.0):
    x, k, ok = descend(lambda p: 2 * (p - 3), np.array([0.0]), lr, 1000, 1e-6)
    print(lr, round(float(x[0]), 3), k, ok)  # lr = 1.0은 기울기가 줄지 않아 max_iter까지 간다

def loss2(p):  # 최솟값 0은 (1, -2)
    return (p[0] - 1) ** 2 + 5 * (p[1] + 2) ** 2

def grad2(p):
    return np.array([2 * (p[0] - 1), 10 * (p[1] + 2)])

p0 = np.array([4.0, 1.0])
for c in range(2):  # 편미분마다 중심차분으로 검사
    e = np.zeros(2)
    e[c] = 1e-5
    assert abs((loss2(p0 + e) - loss2(p0 - e)) / 2e-5 - grad2(p0)[c]) < 1e-6
for lr in (0.15, 0.19, 0.2):  # 이 예에서는 0 < lr < 0.2일 때만 수렴한다
    p, k, ok = descend(grad2, p0, lr, 500, 1e-6)
    print(lr, [round(float(c), 3) for c in p], k, ok)

def w(x):  # 극솟값이 둘인 비볼록 함수
    return x * x * x * x - 3 * x * x + x

for x0 in (-2.0, 2.0):  # 학습률과 반복 조건은 같고 시작점만 다르다
    x, k, ok = descend(lambda p: 4 * p * p * p - 6 * p + 1, np.array([x0]), 0.01, 5000, 1e-8)
    print(x0, round(float(x[0]), 3), round(float(w(x[0])), 3), ok)
x, k, ok = descend(lambda p: np.array([2 * p[0], -2 * p[1]]), np.array([1.0, 0.0]), 0.1, 200, 1e-6)  # x² - y²의 안장점
print([round(float(c), 3) + 0.0 for c in x], ok)  # 기울기가 거의 0이라 멈췄지만 최솟값이 아니다

xd = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
yd = np.array([1.1, 2.9, 5.2, 6.8, 9.1])

def mse(p):  # 직선 p[0]·x + p[1]의 평균제곱오차
    return ((p[0] * xd + p[1] - yd) ** 2).mean()

def mse_grad(p):  # 평균제곱오차의 기울기: 유도는 ML 강의에서 하고 여기서는 주어진 식을 쓴다
    r = p[0] * xd + p[1] - yd
    return np.array([2 * (r * xd).mean(), 2 * r.mean()])

pt = np.array([0.5, 0.5])
for c in range(2):
    e = np.zeros(2)
    e[c] = 1e-5
    assert abs((mse(pt + e) - mse(pt - e)) / 2e-5 - mse_grad(pt)[c]) < 1e-6
p, k, ok = descend(mse_grad, np.zeros(2), 0.1, 5000, 1e-8)
print([round(float(c), 2) for c in p], round(float(mse(np.zeros(2))), 2), round(float(mse(p)), 3), ok)
