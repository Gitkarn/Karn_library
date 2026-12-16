# 문자열 인덱싱·슬라이싱, 메서드, 입출력 (입력은 demo.stdin에서 온다)
word = "Python 3"
print(len(word), word[0], word[-1], word[0:6], word[:3], word[::-1])

# 불변: 글자 하나를 바꾸는 대입은 TypeError
try:
    word[0] = "J"
except TypeError as e:
    print("오류 종류:", type(e).__name__)
print(word.replace("P", "J"), word)  # 메서드는 새 문자열을 주고 원본은 그대로

raw = "  Hello, World  "
clean = raw.strip()  # 양 끝 공백을 없앤 새 문자열
print(repr(clean), clean.lower(), clean.count("l"), clean.find("World"), clean.find("xyz"))
print("World" in clean, clean.startswith("Hello"))

# 입력: input()은 한 줄을 읽어 항상 str로 돌려준다(줄바꿈은 뺀다)
text = input("나이를 입력하세요: ")
print(type(text).__name__, text + text)
age = int(text)  # 숫자로 쓰려면 직접 변환한다
print(f"{age}살은 약 {age * 365:,}일, 내년에는 {age + 1}살")
print("a", "b", sep="-", end="!\n")  # sep은 값 사이, end는 맨 끝에 붙는다

# 유니코드: 문자 수와 바이트 수는 다르다
print(len("한"), len("한".encode("utf-8")), ord("A"), ord("한"), chr(65))
