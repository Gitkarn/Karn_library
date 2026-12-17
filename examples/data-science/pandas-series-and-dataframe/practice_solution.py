# 날씨 기록 거르기 (답안)
import pandas as pd

days = ["mon", "tue", "wed", "thu", "fri", "sat"]
weather = pd.DataFrame({"temp": [18, 21, 25, 19, 23, 27], "rain": [5, 0, 0, 12, 0, 0]}, index=days)  # 행 레이블이 요일 이름이다

warm = weather[weather["temp"] >= 22]
print(warm.index.tolist())  # 1: 마스크로 거른 표의 인덱스가 요일 이름이다
good = weather[(weather["rain"] == 0) & (weather["temp"] >= 20)]
print(len(good))  # 2: 비가 없고 따뜻한 날의 수
print(weather.loc["tue":"thu", "temp"].tolist(), weather.iloc[1:4, 0].tolist())  # 3: loc은 thu를 포함하고 iloc은 위치 4를 포함하지 않는다
print(weather[weather["temp"] >= 40].shape)  # 도전: 오류가 아니라 행이 0개인 표
