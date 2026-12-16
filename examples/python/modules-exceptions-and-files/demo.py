# 모듈, 예외, 텍스트 파일: import, try/except/else/finally, with open (임시 폴더에서만)
import math
import random
import tempfile
from pathlib import Path

print(math.sqrt(16), math.floor(2.7), math.ceil(2.1), math.pi > 3)
print(math.isclose(0.1 + 0.2, 0.3), 0.1 + 0.2 == 0.3)  # 01강의 소수 오차를 허용 오차로 비교
random.seed(7)  # 시드를 고정하면 같은 코드는 같은 난수열을 다시 만든다
first = [random.randint(1, 6) for _ in range(5)]  # 1과 6을 모두 포함
random.seed(7)
second = [random.randint(1, 6) for _ in range(5)]
print(first == second, min(first) >= 1, max(first) <= 6)  # 난수 값 자체는 출력하지 않는다


def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("0으로 나눌 수 없다")
        return None
    else:  # 예외가 없을 때만
        print("나눗셈 성공")
        return result
    finally:  # 어느 쪽으로 끝나든
        print("끝")


print(divide(6, 3))
print(divide(1, 0))


def kind(action):
    try:
        action()
    except (ValueError, IndexError, KeyError, TypeError, ZeroDivisionError, AttributeError) as e:
        return type(e).__name__  # 메시지는 버전마다 다를 수 있어 종류만 본다
    return "예외 없음"


actions = [lambda: int("abc"), lambda: [1][5], lambda: {}["k"], lambda: 1 + "a", lambda: 1 / 0, lambda: "a".nope()]
print([kind(action) for action in actions])

with tempfile.TemporaryDirectory() as folder:  # 임시 폴더: with 블록이 끝나면 통째로 지워진다
    path = Path(folder) / "memo.txt"  # Path / 이름으로 경로를 이어 붙인다
    print(path.exists(), path.name, path.suffix)
    with open(path, "w", encoding="utf-8") as f:  # "w": 쓰기(있으면 비우고 새로 시작)
        f.write("사과\n우유\n")  # write는 줄바꿈을 붙이지 않는다
    with open(path, "a", encoding="utf-8") as f:  # "a": 끝에 덧붙이기
        f.write("빵\n")
    print(f.closed)  # with 블록을 나오면 파일이 닫힌다
    with open(path, encoding="utf-8") as f:  # 모드를 생략하면 "r"(읽기)
        for line in f:  # 파일은 한 줄씩 돌고 줄 끝의 "\n"이 붙어 있다
            print(repr(line))
        print(repr(f.read()))  # 이미 끝까지 읽었으므로 빈 문자열
    with open(path, "w", encoding="utf-8") as f:
        f.write("새 내용\n")  # "w"는 기존 내용을 지운다
    print(path.read_text(encoding="utf-8").strip())
    try:
        open(Path(folder) / "none.txt", encoding="utf-8")
    except FileNotFoundError as e:
        print(type(e).__name__)
print(path.exists())  # 임시 폴더와 함께 사라졌다
