text = input("문장을 입력하세요: ")
clean = text.strip()
print(f"정리 결과: {clean!r}")
print(f"{len(clean)}글자, 첫 글자 {clean[0]}, 마지막 글자 {clean[-1]}")

# 도전 1: 슬라이스로 뒤집기
print(clean[::-1])

# 도전 2: 입력은 str이므로 이어 붙이기와 더하기가 다르다
a = input("첫 번째 수: ")
b = input("두 번째 수: ")
print(a + b, int(a) + int(b))
