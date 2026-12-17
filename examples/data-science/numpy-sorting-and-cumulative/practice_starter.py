# 판매 기록 정리 (뼈대): TODO 부분을 채우세요.
import numpy as np

sales = np.array([12, 7, 20, 7, 18, 15, 9])  # 요일별 판매량
days = np.array(["월", "화", "수", "목", "금", "토", "일"])
target = 60  # 누적 판매량 목표
shops = np.array([[5, 9, 2], [8, 1, 6]])  # 행은 가게 2곳, 열은 3일

# TODO 1: 판매량이 많은 상위 3일의 이름을 np.argsort로 구해 출력하세요.
# TODO 2: 누적 판매량이 target 이상이 되는 첫 요일의 이름을 np.cumsum과 np.argmax로 구해 출력하세요.
# TODO 3: shops에서 가게(행)마다 가장 많이 판 날의 열 위치(argmax)와, 가게 방향(위에서 아래로)으로 누적한 표(cumsum)를 출력하세요.
# 도전: target을 100으로 바꾸면 np.argmax가 0을 돌려줍니다. 어떻게 막을지 정해 구현하세요.
print(sales.shape, days.shape, shops.shape, target)
