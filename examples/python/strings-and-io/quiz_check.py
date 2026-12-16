# 확인 퀴즈의 정답을 실행으로 검증한다. 여기에 적은 assert만 검증되며, 본문 정답과의 일치는 작성자가 맞춘다.
assert type(6 / 3) is float and type(6 // 4) is int and type(6 % 4) is int and type("6") is str  # Q1: B
word = "python"
assert word[1:4] == "yth" and word[2:5] == "tho" and word[-1] == "n"  # Q2: B, 이론 1
s = "banana"
s.replace("a", "o")  # 결과를 받지 않으면 버려진다
assert s == "banana"                          # Q3: banana
n = "12"                                      # input()이 돌려주는 것과 같은 str
try:
    n + 1
except TypeError:
    pass                                      # Q4: str + int는 TypeError
else:
    raise AssertionError("TypeError가 나야 한다")
assert int(n) + 1 == 13 and n + n == "1212"   # Q4: int로 바꾸면 13
assert len("한") == 1 and len("한".encode("utf-8")) == 3  # Q5: 문자 수와 바이트 수
try:
    word[10]
except IndexError:
    pass                                      # 이론 1: 인덱스는 범위를 벗어나면 오류
assert word[10:] == "" and word[2:100] == "thon"  # 이론 1: 슬라이스는 오류 없이 가능한 만큼
try:
    word[0] = "J"
except TypeError:
    pass                                      # 이론 1: 불변
else:
    raise AssertionError("TypeError가 나야 한다")
assert "Jython" == "J" + word[1:] and word == "python"  # 이론 1: 새 문자열을 만들어 이름을 옮긴다
assert " hi ".strip() == "hi" and "Hi".upper() == "HI" and "a-b".replace("-", "+") == "a+b"  # 이론 2
assert "hello".find("l") == 2 and "hello".find("z") == -1 and "hello".count("l") == 2  # 이론 2
assert "ell" in "hello" and "hello".startswith("he")  # 이론 2
assert f"{3.14159:.2f}" == "3.14" and f"{1234567:,}" == "1,234,567" and f"{'a'!r}" == "'a'"  # 이론 2
assert ord("A") == 65 and chr(65) == "A"      # 이론 3
try:
    int("abc")
except ValueError:
    pass                                      # 이론 3: 숫자가 아닌 글자는 ValueError
else:
    raise AssertionError("ValueError가 나야 한다")
print("quiz ok")
