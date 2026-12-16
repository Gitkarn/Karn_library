# 비교, bool, if/elif/else, 논리 연산자, 진리값 (입력은 demo.stdin에서 온다)
print(3 < 5, 3 == 3.0, "a" != "A", "10" < "9", 1 < 5 < 3)  # 비교의 결과는 bool이다
print(type(3 < 5).__name__, True + True, True == 1)  # bool은 int처럼도 계산된다

age = int(input("나이를 입력하세요: "))  # 02강: input은 str이라 int로 바꾼다
if age < 8:  # 위에서부터 처음 참인 갈래 하나만 실행된다
    fee = 0
elif age < 19:
    fee = 3000
else:
    fee = 5000
print(f"입장료: {fee:,}원")

is_adult = age >= 19  # 비교의 결과(bool)에도 이름을 붙일 수 있다
print(age >= 8 and not is_adult, 5 and 7, 0 or 3, "" or "기본값")  # and/or는 결정한 쪽의 값을 준다

count = 0  # 단축 평가: 앞쪽이 결과를 정하면 뒤쪽은 계산하지 않는다
print(count != 0 and 10 / count > 1)  # 10 / 0이 실행되지 않아 오류 없이 False
try:
    print(10 / count > 1)  # 단축 평가가 없으면 ZeroDivisionError
except ZeroDivisionError as e:
    print("오류 종류:", type(e).__name__)

print(bool(0), bool(0.0), bool(""), bool(None), bool("0"), bool("False"), bool(-1))  # 거짓으로 읽히는 값
try:  # 들여쓰기가 틀린 코드는 실행 전에 IndentationError가 난다(코드를 글자로 검사)
    compile("if True:\nprint(1)", "<예>", "exec")
except IndentationError as e:
    print("오류 종류:", type(e).__name__)
