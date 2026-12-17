# 성적 기록 정리 (답안)
import pandas as pd

scores = pd.DataFrame({
    "cls": ["x", "y", "x", "z", "y", "x"],
    "math": [80, None, 90, 70, 85, None],
    "eng": [75, 88, None, 92, 80, 70],
})

print(scores.groupby("cls")["math"].mean().round(1).to_dict())  # 1: NaN을 건너뛴 반별 평균
print(int(scores["math"].isna().sum()), len(scores.dropna(subset=["math"])))  # 2: 결측 2행, 남는 행 4
eng_sum = scores.groupby("cls")["eng"].sum().sort_values(ascending=False)  # 3: 합계가 큰 순서
print(eng_sum.index.tolist())
with_total = scores.assign(total=scores["math"] + scores["eng"])
print(int(with_total["total"].isna().sum()))  # 도전: 둘 중 하나라도 NaN이면 합도 NaN
