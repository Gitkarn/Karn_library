year = int(input("연도를 입력하세요: "))
is_leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
print(f"{year}년 윤년: {is_leap}")

if is_leap:
    print("윤년입니다")
else:
    print("평년입니다")

# 도전 1: 좁은 조건(400의 배수)을 먼저 검사한다
century = int(input("한 번 더 입력하세요: "))
if century % 400 == 0:
    print("400의 배수: 윤년")
elif century % 100 == 0:
    print("100의 배수지만 400의 배수가 아님: 평년")
elif century % 4 == 0:
    print("4의 배수: 윤년")
else:
    print("평년")

# 도전 2: 4의 배수 검사를 맨 앞에 두면 1900도 "4의 배수"에서 끝나 버린다
if century % 4 == 0:
    print("순서를 바꾸면: 4의 배수: 윤년")
elif century % 100 == 0:
    print("순서를 바꾸면: 평년")
