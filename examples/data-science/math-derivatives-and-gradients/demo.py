# 해석적 미분을 중심차분으로 검사한다: 허용 오차 단언, 전방과 중심의 오차, 너무 작은 h, 기울기 벡터
import numpy as np

def p(x):  # 3x^2 - 5x + 2: 거듭제곱(pow) 대신 곱셈만 써서 라이브러리 구현 차이를 피한다
    return 3 * x * x - 5 * x + 2

def dp(x):  # 규칙으로 구한 도함수: (3x^2)' = 6x, (5x)' = 5, 상수의 도함수는 0
    return 6 * x - 5

def forward(f, x, h):
    return (f(x + h) - f(x)) / h  # 전방차분

def central(f, x, h):
    return (f(x + h) - f(x - h)) / (2 * h)  # 중심차분

print([round(forward(p, 2.0, h), 2) for h in (1.0, 0.1, 0.01)], dp(2.0))  # 평균변화율이 접선의 기울기 7로 다가간다
for x in (-1.0, 0.0, 2.5):
    assert abs(central(p, x, 1e-5) - dp(x)) < 1e-6  # 해석적 미분을 허용 오차로 검사한다
print("p' 검사 통과")

def cube(x):
    return x * x * x  # x = 1에서 도함수의 참값은 3

for h in (0.1, 0.01):  # h > 0이고 산술이 정확하면 (근삿값 - 참값)은 전방 3h + h^2, 중심 h^2: 여기서는 abs로 찍는다
    print(h, round(abs(forward(cube, 1.0, h) - 3), 4), round(abs(central(cube, 1.0, h) - 3), 4))
for h in (1e-4, 1e-8, 1e-12):  # float64에서 h가 너무 작으면 f(x + h)와 f(x - h)의 뺄셈이 반올림 오차에 묻힌다
    print(f"{h:.0e}", f"{abs(central(cube, 1.0, h) - 3):.0e}")
print(cube(-0.1) < cube(0.0) < cube(0.1), abs(central(cube, 0.0, 1e-5)) < 1e-9)  # x³에서는 도함수가 0인 0이 극값이 아니다
print(central(abs, 0.0, 1e-5), forward(abs, 0.0, 1e-5))  # |x|는 0에서 미분 가능하지 않은데 중심차분은 0.0이다

def g(x, y):  # f(x, y) = x^2 + 3xy: 편미분 2x + 3y, 3x
    return x * x + 3 * x * y

grad = np.array([central(lambda t: g(t, 2.0), 1.0, 1e-5),  # y를 2.0으로 고정하고 x로 미분
                 central(lambda t: g(1.0, t), 2.0, 1e-5)])  # x를 1.0으로 고정하고 y로 미분
print([round(float(c), 3) for c in grad], np.allclose(grad, [8, 3], atol=1e-6))  # (1, 2)에서 기울기 벡터는 (8, 3)

def rate(u):  # 단위 방향 u로 움직일 때 g의 순간 변화율(중심차분)
    return central(lambda t: g(1.0 + t * u[0], 2.0 + t * u[1]), 0.0, 1e-5)

best = grad / np.linalg.norm(grad)  # 기울기 벡터 방향의 단위 벡터
print([round(float(rate(u)), 2) for u in (best, np.array([1.0, 0.0]), np.array([0.0, 1.0]), -best)])  # 기울기 벡터 방향이 가장 크다
