# 성적 기록 정리 (뼈대): TODO 부분을 채우세요.
import pandas as pd

scores = pd.DataFrame({
    "cls": ["x", "y", "x", "z", "y", "x"],
    "math": [80, None, 90, 70, 85, None],
    "eng": [75, 88, None, 92, 80, 70],
})

# TODO 1: 반(cls)별 math 평균을 groupby로 구해 소수 첫째 자리까지 반올림한 딕셔너리로 출력하세요.
# TODO 2: math가 NaN인 행의 수와, math가 NaN인 행을 dropna(subset=...)로 뺀 표의 행 수를 출력하세요.
# TODO 3: 반별 eng 합계가 큰 순서대로 반 이름 리스트를 출력하세요(sort_values 사용).
# 도전: math와 eng를 더한 total 열을 assign으로 만들고 total이 NaN인 행의 수를 출력하세요.
print(scores.shape)
