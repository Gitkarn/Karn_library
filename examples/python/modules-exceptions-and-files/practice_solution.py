import math
import tempfile
from pathlib import Path

lines = ["민 80", "수 abc", "영 73", "호"]

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "scores.txt"
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")

    scores = []
    bad = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                name, score = line.split()
                value = int(score)
            except ValueError:  # "수 abc"는 int 변환에서, "호"는 split 결과가 하나라 언패킹에서 난다
                bad += 1
            else:
                scores.append(value)

print(scores, bad)
average = sum(scores) / len(scores)
print(average, math.floor(average), math.ceil(average))

# 도전
try:
    open(path, encoding="utf-8")
except FileNotFoundError:
    print("파일 없음")
finally:
    print("처리 끝")
