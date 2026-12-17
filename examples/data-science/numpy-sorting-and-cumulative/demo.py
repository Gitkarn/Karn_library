# 정렬, 중복 제거, 누적합, 위치 찾기, where, axis
import numpy as np

np.set_printoptions(precision=3, suppress=True)  # 보이는 자릿수만 고정한다

sales = np.array([12, 7, 20, 7, 20, 15, 9])  # 요일별 판매량
days = np.array(["월", "화", "수", "목", "금", "토", "일"])

print(np.sort(sales), sales)  # np.sort는 정렬된 복사본이고 sales는 그대로다
mine = sales.copy()
print(mine.sort(), mine)  # a.sort()는 제자리에서 정렬하고 None을 돌려준다

order = np.argsort(sales, kind="stable")  # kind="stable"(또는 stable=True)이면 동점의 원래 순서가 보장된다
print(order, days[order])  # 위치를 다른 배열에 쓰면 짝을 맞춰 정렬된다

values, counts = np.unique(sales, return_counts=True)  # 중복 없는 값(정렬됨)과 개수
print(values, counts)
print(np.cumsum(sales))  # i번째는 sales[0]부터 sales[i]까지의 합
print(np.argmax(sales), np.argmin(sales))  # 동점이면 첫 번째 위치
print(np.where(sales >= 15, "많음", "적음"))  # 조건이 참인 자리는 앞 값, 거짓인 자리는 뒤 값

grid = np.array([[9, 1, 2], [3, 7, 8]])  # shape (2, 3)
print(np.sort(grid), np.sort(grid, axis=0))  # 생략하면 마지막 축(행 안), axis=0은 열 안
print(np.argmax(grid), np.argmax(grid, axis=1))  # 생략하면 평탄화한 위치, axis=1은 행마다
print(np.cumsum(grid), np.cumsum(grid, axis=1))  # 생략하면 평탄화한 1차원
