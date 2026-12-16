# 점수 기록 정리 (뼈대): TODO 부분을 채우세요.
import math
import tempfile
from pathlib import Path

lines = ["민 80", "수 abc", "영 73", "호"]  # 일부러 깨진 줄이 섞여 있다

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "scores.txt"
    # TODO 1: path를 "w" 모드(encoding="utf-8")로 열어 lines의 각 줄 뒤에 "\n"을 붙여 쓰세요.
    # TODO 2: path를 읽기 모드로 열어 한 줄씩 돌며 "이름 점수"로 나누고(name, score = line.split()),
    #         int(score)를 계산하세요. ValueError가 나면 bad를 1 늘리고, 성공하면 else에서 scores에 추가하세요.
    scores = []
    bad = 0
    print(path.name)

# TODO 3: scores와 bad를 출력하고, 평균을 math.floor와 math.ceil로 각각 내림·올림해 출력하세요.
# 도전: 임시 폴더가 지워졌으므로 path를 읽으면 어떤 예외가 날지 예측하고, try/except/finally로 처리한 뒤 finally에서 "처리 끝"을 출력하세요.
print(lines)
