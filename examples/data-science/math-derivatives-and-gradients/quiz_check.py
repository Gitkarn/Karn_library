# 확인 퀴즈와 본문 문장을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
# 수치 미분 대상은 사칙연산(과 abs, 자연수 거듭제곱)만 쓰는 함수로 두어 float64 결과가 정해지게 한다. 부동소수 값은 대개 허용 오차로 비교하고, 결과가 결정적으로 정해진 경우(0.0, 반올림한 값, 대칭이라 정확히 0인 차분)만 ==로 비교한다.
import numpy as np

def fwd(f, x, h):
    return (f(x + h) - f(x)) / h

def bwd(f, x, h):
    return (f(x) - f(x - h)) / h

def cen(f, x, h):
    return (f(x + h) - f(x - h)) / (2 * h)

def sq(x):
    return x * x

def cube(x):
    return x * x * x

# 예측 문제와 이론 1: 평균변화율이 접선의 기울기로 다가간다
assert round((sq(3.1) - sq(3.0)) / 0.1, 3) == 6.1 and round((sq(3.01) - sq(3.0)) / 0.01, 3) == 6.01
rates = [fwd(sq, 3.0, h) for h in (1.0, 0.1, 0.01, 0.001)]
assert all(abs(r - 6) > abs(s - 6) for r, s in zip(rates, rates[1:])) and abs(rates[-1] - 6) < 2e-3  # 6에 다가간다
assert abs(cen(sq, 3.0, 1e-5) - 6) < 1e-6

# 미분 규칙(자연수 n에서 (x^n)' = n x^(n-1), 상수, 상수배, 합): 중심차분과 허용 오차로 확인
def power(n):
    def f(x):
        r = 1.0
        for _ in range(n):
            r *= x
        return r
    return f
for n in range(1, 6):
    for x in (-2.0, 0.0, 0.5, 3.0):
        want = n * x ** (n - 1)
        assert abs(cen(power(n), x, 1e-4) - want) < 1e-5 * (1 + abs(want)), (n, x)
assert cen(lambda x: 7.0, 1.3, 1e-4) == 0
def p(x):
    return 3 * x * x - 5 * x + 2
def dp(x):
    return 6 * x - 5
for x in (-2.0, 0.0, 1.0, 2.5):
    assert abs(cen(p, x, 1e-5) - dp(x)) < 1e-6
    assert abs(cen(lambda t: 4 * sq(t), x, 1e-5) - 4 * 2 * x) < 1e-6 and abs(cen(lambda t: sq(t) + cube(t), x, 1e-5) - (2 * x + 3 * x * x)) < 1e-6
    assert abs(cen(p, x, 1e-5) - (dp(x) + 1)) > 0.5  # dp(x)+1을 넣은 이 검사는 틀린 도함수를 잡는다(검사 잔차 |중심차분 - 후보|가 1e-6 미만이면 통과)
    inner = lambda t: sq(t) + 1
    assert abs(cen(lambda t: cube(inner(t)), x, 1e-5) - 3 * sq(inner(x)) * 2 * x) < 1e-5 * (1 + abs(3 * sq(inner(x)) * 2 * x))  # 연쇄 법칙(이름만 다룬다)
assert abs(cen(p, 2.5, 1e-5) - (dp(2.5) + 1e-8)) < 1e-6  # 참값과 1e-8 다른 후보는 검사 잔차가 1e-6 미만이라 통과한다
low = dp(2.5) - 9.999e-7
assert abs(low - dp(2.5)) < 1e-6 and abs(cen(p, 2.5, 1e-5) - low) >= 1e-6  # 참값과 1e-6 미만으로 달라도 잔차가 1e-6 이상이면 실패한다(중심차분 자체의 오차 약 3e-10)

# 도함수가 0이어도 극값이 아닐 수 있고, 극값인데 미분 불가능한 점도 있다
assert abs(cen(cube, 0.0, 1e-5)) < 1e-9 and all(cube(-t) < cube(0.0) < cube(t) for t in (1e-3, 0.1, 1.0))  # Q2
assert abs(cen(lambda x: x ** 4, 0.0, 1e-5)) < 1e-9 and all(t ** 4 > 0 for t in (-0.1, 0.1))  # 도함수 0이면서 극솟값인 예도 있다
for h in (1e-1, 1e-3, 1e-5, 1e-7):
    assert fwd(abs, 0.0, h) == 1.0 and bwd(abs, 0.0, h) == -1.0 and cen(abs, 0.0, h) == 0.0  # Q4: 미분 가능하지 않은데 중심차분은 0
assert all(abs(t) > abs(0.0) for t in (-0.1, 0.1))  # |x|의 0은 최솟값
assert cen(lambda x: x, 1.0, 1e-5) > 0.99  # [0, 1]에서 x의 최댓값은 끝점 1이고 기울기는 1이다

# 이론 2: 편미분과 기울기 벡터
def g(x, y):
    return x * x + 3 * x * y
for x, y in ((1.0, 2.0), (-1.5, 0.5), (0.0, 0.0)):
    assert abs(cen(lambda t: g(t, y), x, 1e-5) - (2 * x + 3 * y)) < 1e-6 and abs(cen(lambda t: g(x, t), y, 1e-5) - 3 * x) < 1e-6
grad = np.array([8.0, 3.0])
assert np.isclose(np.linalg.norm(grad), np.sqrt(73)) and round(float(np.sqrt(73)), 2) == 8.54
def rate(f, p, u, h=1e-5):  # 단위 방향 u로 움직일 때 f의 순간 변화율
    return cen(lambda t: f(p[0] + t * u[0], p[1] + t * u[1]), 0.0, h)
angles = np.linspace(0, 2 * np.pi, 3600, endpoint=False)
dirs = np.stack([np.cos(angles), np.sin(angles)], axis=1)  # 단위 방향 3600개
vals = np.array([rate(g, (1.0, 2.0), u) for u in dirs])
assert np.allclose(vals, dirs @ grad, atol=1e-6)  # 방향 도함수 = 기울기 벡터와 단위 방향의 내적
assert vals.max() <= np.linalg.norm(grad) + 1e-6 and abs(vals.max() - np.sqrt(73)) < 1e-3  # 가장 빠른 증가율은 ‖기울기 벡터‖
best = dirs[vals.argmax()]
assert np.dot(best, grad / np.linalg.norm(grad)) > 0.9999  # 그 방향은 기울기 벡터의 방향
assert abs(vals.min() + np.sqrt(73)) < 1e-3  # 반대 방향이 가장 빠른 감소
assert round(rate(g, (1.0, 2.0), (1.0, 0.0)), 6) == 8.0 and round(rate(g, (1.0, 2.0), (0.0, 1.0)), 6) == 3.0  # 축 방향은 편미분
def saddle(x, y):
    return x * x - y * y
assert cen(lambda t: saddle(t, 0.0), 0.0, 1e-5) == 0 and cen(lambda t: saddle(0.0, t), 0.0, 1e-5) == 0  # 기울기 벡터가 0이다
assert all(rate(saddle, (0.0, 0.0), u) == 0 for u in dirs[::100])  # 이 예에서는 어느 방향으로도 순간 변화율이 0이라 가장 빠른 방향이 정해지지 않는다
assert saddle(0.1, 0.0) > saddle(0.0, 0.0) > saddle(0.0, 0.1)  # 그래도 극값이 아니다(안장점)
def bowl(x, y):
    return x * x + y * y
assert bowl(0.0, 0.0) < min(bowl(0.1, 0.0), bowl(0.0, 0.1), bowl(-0.1, 0.0), bowl(0.0, -0.1))  # 기울기 벡터 0이 극값인 경우도 있다
def q3(x, y):
    return x * x * y + y
assert abs(cen(lambda t: q3(t, 2.0), 1.0, 1e-5) - 4) < 1e-6 and abs(cen(lambda t: q3(1.0, t), 2.0, 1e-5) - 2) < 1e-6  # Q3

# 이론 3: 전방·중심차분의 오차와 너무 작은 h
for h in (0.1, 0.01, 0.001):
    assert abs((fwd(cube, 1.0, h) - 3) - (3 * h + h * h)) < 1e-9 and abs((cen(cube, 1.0, h) - 3) - h * h) < 1e-9  # 오차 항등식
assert abs((fwd(cube, 1.0, -0.1) - 3) - (3 * -0.1 + 0.01)) < 1e-9 and round(abs(fwd(cube, 1.0, -0.1) - 3), 2) == 0.29  # h < 0이면 부호 있는 차이는 -0.29, 절댓값은 0.29
assert round(abs(fwd(cube, 1.0, 0.1) - 3), 4) == 0.31 and round(abs(cen(cube, 1.0, 0.1) - 3), 4) == 0.01
e = lambda f, h: abs(f(cube, 1.0, h) - 3)
assert abs(e(fwd, 0.1) / e(fwd, 0.05) - 2) < 0.1 and abs(e(cen, 0.1) / e(cen, 0.05) - 4) < 0.1  # h를 절반으로: 전방 약 2배, 중심 약 4배 감소
assert all(e(cen, h) < e(fwd, h) for h in (0.1, 0.01, 1e-3, 1e-4, 1e-5, 1e-6))  # 이 예에서 h=1e-6까지는 중심차분이 더 정확(1e-8 이하에서는 반올림 오차 때문에 일반 명제가 아니다)
hs = [10.0 ** -k for k in range(1, 15)]
errs = [e(cen, h) for h in hs]
best_h = hs[int(np.argmin(errs))]
assert 1e-7 <= best_h <= 1e-4  # 이 예에서 확인한 10의 거듭제곱 h 중 가장 정확한 것은 중간 어딘가
assert e(cen, 1e-12) > 1000 * e(cen, 1e-4) and e(cen, 1e-12) > e(cen, 1e-5)  # Q5: 너무 작으면 오히려 커진다
assert e(cen, 2.0 ** -40) == 0.0 and e(cen, 2.0 ** -20) == 0.0  # 이 예의 float64 계산에서 h=2**-20, 2**-40의 오차는 0.0이다(작을수록 나빠진다는 보장은 없다)
assert e(cen, 2.0 ** -3) == 2.0 ** -6  # 1 ± h가 정확해도 h=2**-3은 오차 h**2: 정확한 표현은 오차 0의 충분조건이 아니다
assert 1e-5 < e(cen, 1e-12) < 1e-3 and 1e-9 < e(cen, 1e-4) < 1e-7  # 본문의 약 1e-4, 약 1e-8
assert 0.01 < e(cen, 1e-12) / (np.finfo(float).eps * 1.0 / 1e-12) < 10  # 대략 eps × |f| / h 크기
print("quiz ok")
