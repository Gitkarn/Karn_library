import numpy as np

sales = np.array([12, 7, 20, 7, 18, 15, 9])
days = np.array(["월", "화", "수", "목", "금", "토", "일"])
target = 60
shops = np.array([[5, 9, 2], [8, 1, 6]])

top3 = np.argsort(sales)[::-1][:3]  # 상위 3개 값(20, 18, 15)에 동점이 없어 정렬 방식과 무관하다
print(days[top3])

total = np.cumsum(sales)
print(total, days[np.argmax(total >= target)])  # 참인 첫 위치를 찾는 관용구


def first_reach(total, target):
    reached = total >= target
    return int(np.argmax(reached)) if reached.any() else None  # 하나도 없으면 argmax는 0이므로 먼저 확인


print(first_reach(total, 100))  # 도전: 도달하지 못하면 None

print(shops.argmax(axis=1))  # 가게마다 가장 많이 판 날의 열 위치
print(shops.cumsum(axis=0))  # 열마다 위에서 아래로(가게 방향으로) 누적
