# 날씨 기록 거르기 (뼈대): TODO 부분을 채우세요.
import pandas as pd

days = ["mon", "tue", "wed", "thu", "fri", "sat"]
weather = pd.DataFrame({"temp": [18, 21, 25, 19, 23, 27], "rain": [5, 0, 0, 12, 0, 0]}, index=days)  # 행 레이블이 요일 이름이다

# TODO 1: temp가 22 이상인 요일의 이름을 리스트로 출력하세요(인덱스는 weather.index).
# TODO 2: rain이 0이고 temp가 20 이상인 날의 수를 len으로 출력하세요.
# TODO 3: tue부터 thu까지의 temp를 loc으로 구해 리스트로 출력하고, 같은 결과를 iloc으로도 구해 출력하세요.
# 도전: temp가 40 이상인 행을 거르면 오류가 날까요, 빈 표가 될까요? shape를 출력해 확인하세요.
print(weather.shape)
