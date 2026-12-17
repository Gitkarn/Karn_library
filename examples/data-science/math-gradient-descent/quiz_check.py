# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 각 문장은 아래의 함수·학습률·시작점에서만 확인한 것이고 일반 정리로 쓰지 않는다. 부동소수 값은 허용 오차로 비교하고,
# 곱셈·덧셈만으로 결정되는 값(0.0, 6.0, 반올림한 값)만 ==로 비교한다. 발산하는 경우는 기울기가 1e6을 넘으면 멈춰 넘침 경고를 피한다.
import numpy as np

def central(f, x, h):
    return (f(x + h) - f(x - h)) / (2 * h)

def norm(g):
    return float(np.sqrt((g * g).sum()))

def descend(grad, x, lr, max_iter, tol, blow=1e6):  # (마지막 x, 갱신 횟수, 기울기 노름 < tol로 멈췄는가, 마지막 판정에 쓴 노름)
    for k in range(max_iter):
        g = grad(x)
        n = norm(g)
        if n < tol:
            return x, k, True, n
        if n > blow:
            return x, k, False, n
        x = x - lr * g
    return x, max_iter, False, norm(grad(x))

def f(x):
    return (x - 3) * (x - 3)

def df(x):
    return 2 * (x - 3)

def path(lr, steps=10, x=0.0):
    xs = [x]
    for _ in range(steps):
        xs.append(xs[-1] - lr * df(xs[-1]))
    return xs

# 예측 문제와 이론 1
assert [round(x, 3) for x in path(0.1, 3)[1:]] == [0.6, 1.08, 1.464]
for x in (-1.0, 0.0, 2.5, 7.0):
    assert abs(central(f, x, 1e-5) - df(x)) < 1e-6  # 도함수 검사
# 이론 2: 이 f에서 갱신은 (x - 3)을 (1 - 2·lr)배로 만든다(식을 전개하면 x - lr·2(x - 3) - 3 = (1 - 2·lr)(x - 3))
for lr in (0.05, 0.1, 0.5, 0.9, 1.0, 1.1, 1.5):
    xs = path(lr)
    assert np.allclose([x - 3 for x in xs], [(1 - 2 * lr) ** k * -3 for k in range(11)], atol=1e-9, rtol=1e-9), lr
# 0 < lr < 1이면 거리와 손실이 매 단계 줄고(오차가 0이 되기 전까지) 3으로 다가간다, lr = 1이면 0과 6을 오간다, lr > 1이면 손실이 늘어난다
for lr in (0.05, 0.1, 0.3, 0.7, 0.9, 0.99):
    xs = path(lr, 20)
    d = [abs(x - 3) for x in xs]
    assert all(a > b for a, b in zip(d, d[1:])) and all(f(a) > f(b) for a, b in zip(xs, xs[1:])), lr
assert path(0.5, 3) == [0.0, 3.0, 3.0, 3.0]  # lr = 0.5는 이 f에서 한 번에 3(그 뒤에는 기울기가 0이라 그대로)
assert path(1.0, 5) == [0.0, 6.0, 0.0, 6.0, 0.0, 6.0] and all(f(x) == 9.0 for x in path(1.0, 5))  # Q2: 6.0, 손실은 그대로
for lr in (1.01, 1.1, 1.5, 2.0):
    ls = [f(x) for x in path(lr, 10)]
    assert all(a < b for a, b in zip(ls, ls[1:])), lr
assert all(abs(a - b) < 1e-9 for a, b in zip([f(x) for x in path(0.1, 10)], [f(x) for x in path(0.9, 10)]))  # lr 0.1과 0.9는 |1 - 2·lr|이 같다
assert abs(f(path(0.9, 1)[1]) / f(0.0) - 0.64) < 1e-12  # Q3: 손실이 0.64배
xs9 = path(0.9)
assert all((a - 3) * (b - 3) < 0 for a, b in zip(xs9, xs9[1:]))  # Q3: lr = 0.9는 3의 양쪽을 오가지만 손실은 줄었다(위 assert)
for x in (-5.0, 0.0, 2.9, 3.0, 10.0):  # 기울기 크기와 거리: 이 f에서 |x - 3| = |f'(x)| / 2
    assert abs(abs(x - 3) - abs(df(x)) / 2) < 1e-12
# 수렴 판정: tol과 max_iter
g1 = lambda p: 2 * (p - 3)
x, k, ok, n = descend(g1, np.array([0.0]), 0.1, 1000, 1e-6)
assert ok and k == 70 and n < 1e-6 and abs(x[0] - 3) < 0.5e-6  # 기울기 기준으로 멈춘 점의 거리는 tol / 2 미만(이 f에서)
for lr, steps in ((1.0, 1000), (1.1, 50)):  # 진동·발산에서는 기울기가 줄지 않아 max_iter까지 간다(발산 쪽은 기울기가 1e6을 넘기 전의 50번)
    x, k, ok, n = descend(g1, np.array([0.0]), lr, steps, 1e-6)
    assert (not ok) and k == steps and n >= 6.0 - 1e-12, lr
# 시작점·종료 조건: x = 3에서는 모든 lr에서 3에 머문다, 3 + 1e-8은 초기 노름 2e-8 < tol이라 갱신 0번에 끝난다(그래서 η ≥ 1 서술에는 두 조건이 필요하다)
for lr in (0.5, 1.0, 1.5, 3.0):
    assert all(x == 3.0 for x in path(lr, 10, 3.0))
x, k, ok, n = descend(g1, np.array([3 + 1e-8]), 1.0, 1000, 1e-6)
assert ok and k == 0 and n < 1e-6
x, k, ok, n = descend(g1, np.array([0.0]), 1.0, 20, 1e-6)  # 정지점이 아니고 초기 노름 6 >= tol이면 η = 1은 끝까지 간다
assert (not ok) and k == 20 and n == 6.0
# 작은 기울기 노름은 정지점이나 최솟값에 가깝다는 보장이 아니다: 1e-12·x²는 x = 1000에서 노름 2e-9 < tol인데 정지점 0까지 거리는 1000, exp(-x)는 정지점이 없는데도 x = 20에서 노름이 같은 조건을 채운다
x, k, ok, n = descend(lambda p: 2e-12 * p, np.array([1000.0]), 0.1, 10, 1e-6)
assert ok and k == 0 and abs(n - 2e-9) < 1e-15 and x[0] == 1000.0
x, k, ok, n = descend(lambda p: -np.exp(-p), np.array([20.0]), 0.1, 10, 1e-6)  # f = exp(-x)의 기울기 -exp(-x)는 어디서도 0이 아니다
assert ok and k == 0 and 0 < n < 1e-6 and np.exp(-20.0) > 0
# 종료 사유가 max_iter이면 거리를 알 수 없다: x0 = 0, lr = 0.1, max_iter = 1이면 0.6에서 멈춰 거리 2.4
x, k, ok, n = descend(g1, np.array([0.0]), 0.1, 1, 1e-6)
assert (not ok) and k == 1 and abs(x[0] - 0.6) < 1e-12 and abs(abs(x[0] - 3) - 2.4) < 1e-12
# 정지 판정에 쓰이는 노름이 tol에서 충분히 떨어져 있어 반복 횟수가 반올림에 흔들리지 않는다
def margin(grad, p, lr, k):  # k번째와 k - 1번째 노름
    x = p
    ns = []
    for _ in range(k + 1):
        g = grad(x)
        ns.append(norm(g))
        x = x - lr * g
    return ns[-2], ns[-1]
a, b = margin(g1, np.array([0.0]), 0.1, 70)
assert a > 1e-6 * 1.01 and b < 1e-6 * 0.99

# 2변수 이차 손실
def loss2(p):
    return (p[0] - 1) ** 2 + 5 * (p[1] + 2) ** 2
def grad2(p):
    return np.array([2 * (p[0] - 1), 10 * (p[1] + 2)])
p0 = np.array([4.0, 1.0])
for c in range(2):
    e = np.zeros(2)
    e[c] = 1e-5
    assert abs((loss2(p0 + e) - loss2(p0 - e)) / 2e-5 - grad2(p0)[c]) < 1e-6
conv = {}
for i in range(1, 41):  # lr = 0.01 ... 0.40
    lr = round(i * 0.01, 2)
    p, k, ok, n = descend(grad2, p0, lr, 3000, 1e-6)
    conv[lr] = (ok, k)
    if ok:
        assert np.allclose(p, [1, -2], atol=1e-5)
assert all(conv[lr][0] == (lr < 0.2) for lr in conv)  # 이 예에서는 0 < lr < 0.2일 때만 수렴(격자 0.01 간격에서 확인)
starts = [np.array(v) for v in ([4.0, 1.0], [-3.0, 5.0], [0.0, -2.5], [1.0, -2.0], [4.0, -2.0])]
for lr in conv:  # 시작점 5개(y = -2인 둘 포함) 모두에서 수렴하는 것은 lr < 0.2뿐: lr >= 0.2는 y != -2인 시작점이 실패한다
    assert all(descend(grad2, st, lr, 3000, 1e-6)[2] for st in starts) == (lr < 0.2), lr
assert conv[0.15][1] == 44 and conv[0.19][1] == 164 and conv[0.1][1] == 70 and conv[0.19][1] > conv[0.15][1]  # 큰 lr이 항상 빠르지는 않다
p, k, ok, n = descend(grad2, np.array([4.0, -2.0]), 0.3, 500, 1e-6)  # y = -2에서 시작하면 y의 기울기가 0이라 lr = 0.3도 x만 수렴하고 끝난다(0 < lr < 0.2는 모든 시작점에서 수렴하기 위한 조건)
assert ok and k == 18 and p[1] == -2.0 and abs(p[0] - 1) < 1e-5
p, k, ok, n = descend(grad2, p0, 0.2, 500, 1e-6)
assert not ok and k == 500 and abs(p[0] - 1) < 1e-6 and abs(abs(p[1] + 2) - 3) < 1e-9  # lr = 0.2: x는 수렴하고 y만 -2 ± 3을 오간다
assert abs(abs(1 - 10 * 0.19) - 0.9) < 1e-12 and abs(abs(1 - 10 * 0.15) - 0.5) < 1e-12 and abs(1 - 10 * 0.2) == 1.0  # y 좌표의 배율 1 - 10·lr
a, b = margin(grad2, p0, 0.19, 164)
assert a > 1e-6 * 1.01 and b < 1e-6 * 0.99
a, b = margin(grad2, p0, 0.15, 44)
assert a > 1e-6 * 1.01 and b < 1e-6 * 0.99

# 이론 3: 비볼록 함수와 안장점
def w(x):
    return x * x * x * x - 3 * x * x + x
dw = lambda p: 4 * p * p * p - 6 * p + 1
roots = np.sort(np.roots([4, 0, -6, 1]).real)
assert np.allclose(roots, [-1.3008, 0.1699, 1.1309], atol=1e-4) and all(abs(dw(r)) < 1e-9 for r in roots)
assert w(roots[0]) < w(roots[2]) and w(roots[2] + 0.01) > w(roots[2]) < w(roots[2] - 0.01)  # 1.131은 국소 극솟값이지만 전역은 아니다
assert w(roots[1] + 0.01) < w(roots[1]) > w(roots[1] - 0.01)  # 0.170은 극댓값(기울기 0이어도 최솟값이 아니다)
dest = {}
for x0 in (-2.0, 2.0, 0.5, -0.1):
    x, k, ok, n = descend(dw, np.array([x0]), 0.01, 5000, 1e-8)
    assert ok
    dest[x0] = round(float(x[0]), 3)
assert dest == {-2.0: -1.301, 2.0: 1.131, 0.5: 1.131, -0.1: -1.301}
assert round(float(w(-1.301)), 3) == -3.514 and round(float(w(1.131)), 3) == -1.07
for x0 in np.arange(-2.0, 2.01, 0.1):  # 이 w와 lr = 0.01에서는 0.17을 경계로 도착점이 갈린다(경계 부근은 제외)
    if abs(x0 - 0.1699) > 0.05:
        x, k, ok, n = descend(dw, np.array([x0]), 0.01, 5000, 1e-8)
        assert ok and (abs(x[0] - roots[0]) < 1e-3 if x0 < 0.1699 else abs(x[0] - roots[2]) < 1e-3), x0
def saddle(p):
    return p[0] * p[0] - p[1] * p[1]
gs = lambda p: np.array([2 * p[0], -2 * p[1]])
x, k, ok, n = descend(gs, np.array([1.0, 0.0]), 0.1, 200, 1e-6)
assert ok and norm(x) < 1e-5 and saddle(np.array([0.0, 0.1])) < saddle(np.array([0.0, 0.0])) < saddle(np.array([0.1, 0.0]))  # Q5: (0, 0)은 최솟값이 아니다
x, k, ok, n = descend(gs, np.array([1.0, 1e-6]), 0.1, 200, 1e-6)
assert (not ok) and abs(x[1]) > 1e3 and saddle(x) < -1e6  # y가 1e-6만 어긋나도 벗어나며 이 함수는 아래로 끝이 없어 최솟값이 없다
assert saddle(np.array([0.0, 100.0])) == -10000.0 and round(float(saddle(np.array([0.0, 0.1]))), 2) == -0.01  # Q5의 -0.01
# 볼록: (x - 3)²는 어느 두 점의 선분도 그래프 위(또는 위에 닿음)에 있고(격자 확인), w는 두 극솟값 근처의 두 점과 중점이 이 조건을 어긴다
grid = np.linspace(-5.0, 8.0, 27)
assert all(f((a + b) / 2) <= (f(a) + f(b)) / 2 + 1e-12 for a in grid for b in grid)
assert w(0.0) > (w(-1.301) + w(1.131)) / 2

# 작은 직선 맞추기(평균제곱오차)
xd = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
yd = np.array([1.1, 2.9, 5.2, 6.8, 9.1])
def mse(p):
    return ((p[0] * xd + p[1] - yd) ** 2).mean()
def mse_grad(p):
    r = p[0] * xd + p[1] - yd
    return np.array([2 * (r * xd).mean(), 2 * r.mean()])
for pt in ([0.5, 0.5], [0.0, 0.0], [2.0, -1.0], [-3.0, 4.0]):
    pt = np.array(pt)
    for c in range(2):
        e = np.zeros(2)
        e[c] = 1e-5
        assert abs((mse(pt + e) - mse(pt - e)) / 2e-5 - mse_grad(pt)[c]) < 1e-6 * (1 + abs(mse_grad(pt)[c]))
p, k, ok, n = descend(mse_grad, np.zeros(2), 0.1, 5000, 1e-8)
xm, ym = xd.mean(), yd.mean()
w_ls = ((xd - xm) * (yd - ym)).sum() / ((xd - xm) ** 2).sum()  # 독립적인 확인: 최소제곱의 닫힌 형태(본문에서는 다루지 않는다)
assert ok and np.allclose(p, [w_ls, ym - w_ls * xm], atol=1e-6) and [round(float(c), 2) for c in p] == [1.99, 1.04]
assert round(float(mse(np.zeros(2))), 2) == 33.14 and round(float(mse(p)), 3) == 0.021
x = np.zeros(2)
ls = [mse(x)]
for _ in range(100):
    x = x - 0.1 * mse_grad(x)
    ls.append(mse(x))
assert all(a > b for a, b in zip(ls, ls[1:]))  # 이 예, lr = 0.1에서는 처음 100번 손실이 매번 줄었다
for lr, want in ((0.05, True), (0.14, True), (0.16, False)):
    assert descend(mse_grad, np.zeros(2), lr, 200 if not want else 20000, 1e-8)[2] == want, lr  # 이 예에서 lr 0.14는 수렴, 0.16은 발산
a, b = margin(mse_grad, np.zeros(2), 0.1, k)
assert a > 1e-8 * 1.01 and b < 1e-8 * 0.99 and k == 273

# Q1 (15강 복습): g(x, y) = x^2 + 3xy의 (1, 2)에서 기울기 벡터 (8, 3), lr = 0.1로 한 번 갱신
g = lambda p: p[0] * p[0] + 3 * p[0] * p[1]
gg = np.array([central(lambda t: g(np.array([t, 2.0])), 1.0, 1e-5), central(lambda t: g(np.array([1.0, t])), 2.0, 1e-5)])
assert np.allclose(gg, [8, 3], atol=1e-6) and np.allclose(np.array([1.0, 2.0]) - 0.1 * np.array([8.0, 3.0]), [0.2, 1.7])
assert g(np.array([0.2, 1.7])) < g(np.array([1.0, 2.0]))  # 이 예에서는 한 번 갱신하면 값이 줄었다(보장은 아니다)
print("quiz ok")
