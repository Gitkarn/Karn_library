# 확률 기초: 표본공간·사건, 조건부확률·독립, 기댓값, 큰 수의 법칙 시뮬레이션
from fractions import Fraction
from itertools import product

import numpy as np

space = set(product(range(1, 7), repeat=2))  # 표본공간: 주사위 두 개, 동등하게 가능한 36개 결과


def P(event):  # 결과가 동등하게 가능할 때만 P = 사건의 결과 수 / 전체 결과 수
    return Fraction(len(event), len(space))


first_even = {w for w in space if w[0] % 2 == 0}  # 사건은 표본공간의 부분집합
second_big = {w for w in space if w[1] >= 5}
low, high = {w for w in space if sum(w) == 2}, {w for w in space if sum(w) == 12}
big_sum = {w for w in space if sum(w) >= 10}
six = {w for w in space if w[0] == 6}

print(P(first_even), P(second_big), P(first_even & second_big))  # 곱과 같으면 독립
print(P(first_even & second_big) == P(first_even) * P(second_big))  # 독립의 정의
print(P(first_even | second_big) == P(first_even) + P(second_big) - P(first_even & second_big))  # 일반 덧셈
print(P(low & high), P(low | high) == P(low) + P(high), P(low & high) == P(low) * P(high))  # 배반이지만 독립이 아니다
print(P(big_sum), P(big_sum & six) / P(six))  # 조건부확률 P(A|B) = P(A∩B) / P(B), P(B) > 0일 때

die = range(1, 7)
mean_die = sum(Fraction(x, 6) for x in die)  # 기댓값 = 값 x 확률의 합
print(mean_die, sum(Fraction(x + y, 36) for x, y in space))  # 합의 기댓값은 기댓값의 합(독립이 아니어도)

rng = np.random.default_rng(2025)  # 같은 시드의 값은 같은 NumPy 빌드·환경에서 같은 호출 순서·인자일 때만 같다고 기대한다. 값은 찍지 않는다
flips = rng.random(200_000) < 0.5  # 공정한 동전 20만 번(True가 앞면)
print(flips.shape, abs(flips.mean() - 0.5) < 0.01)  # 큰 수의 법칙: 비율이 0.5 근처
five = flips[:-5] & flips[1:-4] & flips[2:-3] & flips[3:-2] & flips[4:-1]  # 앞면이 5번 연속 끝난 자리
print(five.sum() > 3_000, abs(flips[5:][five].mean() - 0.5) < 0.05)  # 그다음 한 번의 앞면 비율도 0.5 근처
